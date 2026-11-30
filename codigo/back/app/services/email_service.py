"""Envio de e-mails pela API HTTP do Mailtrap ou por SMTP.

Com ``MAILTRAP_API_TOKEN`` definido, os e-mails vão pela API HTTP da caixa de
teste do Mailtrap: é o caminho em produção, porque o Railway bloqueia SMTP nos
planos gratuitos. Sem o token, vão por SMTP com os dados de ``MAIL_*``.
"""
import base64
import json
import logging
import smtplib
import time
import urllib.error
import urllib.request
from email.message import EmailMessage

from flask import current_app

log = logging.getLogger(__name__)

TIMEOUT = 10  # segundos; um servidor lento não pode travar o envio
TENTATIVAS = 3  # caixas de teste, como o Mailtrap, limitam os e-mails por segundo
ESPERA_ENTRE_TENTATIVAS = 2  # segundos

URL_API_MAILTRAP = "https://sandbox.api.mailtrap.io/api/send/{caixa}"
LIMITE_DE_ENVIOS = 429  # status HTTP de "muitas requisições"


class EmailService:
    def enviar(self, destinatario, assunto, corpo, html=None, imagens=None):
        """``corpo`` é o texto puro; ``html`` é a versão alternativa opcional.

        ``imagens`` ({nome: bytes PNG}) vão embutidas no HTML, que as referencia
        como ``cid:<nome>``. Leitores sem HTML mostram só o texto.
        """
        cfg = current_app.config
        if cfg["MAILTRAP_API_TOKEN"]:
            entregar = self._entregar_pela_api
        elif cfg["MAIL_HOST"]:
            entregar = self._entregar_por_smtp
        else:
            log.warning("E-mail não configurado; mensagem para %s não enviada", destinatario)
            return False

        try:
            entregar(cfg, destinatario, assunto, corpo, html, imagens or {})
            return True
        except Exception:
            # Falha de e-mail não deve desfazer a transação já gravada.
            log.exception("Falha ao enviar e-mail para %s", destinatario)
            return False

    def _entregar_pela_api(self, cfg, destinatario, assunto, corpo, html, imagens):
        dados = {
            "from": {"email": cfg["MAIL_FROM"], "name": "Moeda Estudantil"},
            "to": [{"email": destinatario}],
            "subject": assunto,
            "text": corpo,
        }
        if html:
            dados["html"] = html
            dados["attachments"] = [
                {
                    "content": base64.b64encode(png).decode(),
                    "filename": f"{nome}.png",
                    "type": "image/png",
                    "disposition": "inline",
                    "content_id": nome,
                }
                for nome, png in imagens.items()
            ]

        requisicao = urllib.request.Request(
            URL_API_MAILTRAP.format(caixa=cfg["MAILTRAP_INBOX_ID"]),
            data=json.dumps(dados).encode(),
            headers={"Api-Token": cfg["MAILTRAP_API_TOKEN"], "Content-Type": "application/json"},
            method="POST",
        )

        def postar():
            with urllib.request.urlopen(requisicao, timeout=TIMEOUT):
                pass

        def limitado(erro):
            return isinstance(erro, urllib.error.HTTPError) and erro.code == LIMITE_DE_ENVIOS

        self._com_tentativas(postar, limitado)

    def _entregar_por_smtp(self, cfg, destinatario, assunto, corpo, html, imagens):
        msg = EmailMessage()
        msg["From"] = cfg["MAIL_FROM"]
        msg["To"] = destinatario
        msg["Subject"] = assunto
        msg.set_content(corpo)
        if html:
            msg.add_alternative(html, subtype="html")
            parte_html = msg.get_payload()[1]
            for nome, png in imagens.items():
                parte_html.add_related(png, "image", "png", cid=f"<{nome}>", filename=f"{nome}.png")

        # Depois de uma recusa a conexão fica em um estado inválido, então cada
        # tentativa abre uma conexão nova.
        def conectar_e_enviar():
            with smtplib.SMTP(cfg["MAIL_HOST"], cfg["MAIL_PORT"], timeout=TIMEOUT) as smtp:
                if cfg["MAIL_USE_TLS"]:
                    smtp.starttls()
                if cfg["MAIL_USER"]:
                    smtp.login(cfg["MAIL_USER"], cfg["MAIL_PASSWORD"])
                smtp.send_message(msg)

        def limitado(erro):
            return isinstance(erro, smtplib.SMTPDataError)

        self._com_tentativas(conectar_e_enviar, limitado)

    def _com_tentativas(self, entregar, limitado):
        """Repete a entrega quando o servidor recusa por excesso de envios."""
        for tentativa in range(1, TENTATIVAS + 1):
            try:
                return entregar()
            except Exception as erro:
                if not limitado(erro) or tentativa == TENTATIVAS:
                    raise
                time.sleep(ESPERA_ENTRE_TENTATIVAS)
