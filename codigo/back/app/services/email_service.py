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
# O Mailtrap conta o limite de envios em janelas de 10 segundos. Três esperas
# de 5 s atravessam a janela; como a entrega roda em segundo plano, a espera
# não atrasa a resposta da requisição.
TENTATIVAS = 4
ESPERA_ENTRE_TENTATIVAS = 5  # segundos, quando o servidor não diz quanto esperar
ESPERA_MAXIMA = 30  # segundos; ignora um Retry-After exagerado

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

        def espera_se_limitado(erro):
            if not isinstance(erro, urllib.error.HTTPError) or erro.code != LIMITE_DE_ENVIOS:
                return None
            # A API pode dizer quanto esperar no header Retry-After (em segundos).
            try:
                return min(float(erro.headers.get("Retry-After")), ESPERA_MAXIMA)
            except (TypeError, ValueError):
                return ESPERA_ENTRE_TENTATIVAS

        self._com_tentativas(postar, espera_se_limitado)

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

        def espera_se_limitado(erro):
            return ESPERA_ENTRE_TENTATIVAS if isinstance(erro, smtplib.SMTPDataError) else None

        self._com_tentativas(conectar_e_enviar, espera_se_limitado)

    def _com_tentativas(self, entregar, espera_se_limitado):
        """Repete a entrega quando o servidor recusa por excesso de envios.

        ``espera_se_limitado(erro)`` devolve quantos segundos esperar antes da
        próxima tentativa, ou ``None`` quando o erro não é de limite.
        """
        for tentativa in range(1, TENTATIVAS + 1):
            try:
                return entregar()
            except Exception as erro:
                espera = espera_se_limitado(erro)
                if espera is None or tentativa == TENTATIVAS:
                    raise
                time.sleep(espera)
