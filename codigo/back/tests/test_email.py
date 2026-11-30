import io
import json
import smtplib
import threading
import urllib.error
from unittest import mock

from sqlalchemy import event
from sqlalchemy.exc import IntegrityError

from app.models.transacao import EnvioMoeda

PROFESSOR = {
    "nome": "Carla", "email": "carla@puc.br", "cpf": "11111111111",
    "departamento": "Computação", "instituicaoId": 1, "senha": "senha123",
}
ALUNO = {
    "nome": "Ana", "email": "ana@gmail.com", "cpf": "22222222222",
    "rg": "MG1", "endereco": "Rua A", "curso": "ES",
    "instituicaoId": 1, "senha": "senha123",
}


def _envio(client, entrar):
    """Cadastra professor e aluno e devolve o envio e o login do professor."""
    client.post("/api/professores", json=PROFESSOR)
    aluno = client.post("/api/alunos", json=ALUNO).get_json()
    envio = {"alunoId": aluno["id"], "valor": 100, "mensagem": "Ótima participação"}
    return envio, entrar(PROFESSOR["email"])


def _configurar_smtp(client):
    client.application.config.update(
        MAIL_HOST="smtp.teste",
        MAIL_PORT=587,
        MAIL_USER="usuario",
        MAIL_PASSWORD="segredo",
        MAIL_USE_TLS=True,
    )


def _mensagens(smtp):
    conexao = smtp.return_value.__enter__.return_value
    return {
        chamada.args[0]["To"]: chamada.args[0]
        for chamada in conexao.send_message.call_args_list
    }


def test_professor_e_aluno_recebem_templates_diferentes(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)

    with mock.patch("smtplib.SMTP") as smtp:
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    mensagens = _mensagens(smtp)
    assert mensagens.keys() == {"carla@puc.br", "ana@gmail.com"}

    professor = mensagens["carla@puc.br"]
    assert professor["Subject"] == "Envio de moedas confirmado"
    corpo = professor.get_content()
    assert "Confirmamos que o seu envio" in corpo
    assert "Aluno: Ana" in corpo
    assert "saldo atual é de 900" in corpo

    aluno = mensagens["ana@gmail.com"]
    assert aluno["Subject"] == "Você recebeu moedas!"
    corpo = aluno.get_content()
    assert "Você recebeu moedas" in corpo
    assert "Professor: Carla" in corpo
    assert "Ótima participação" in corpo
    assert "saldo atual é de 100" in corpo


def test_usa_as_credenciais_e_o_timeout_configurados(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)

    with mock.patch("smtplib.SMTP") as smtp:
        client.post("/api/transacoes", json=envio, headers=cabecalho)

    smtp.assert_called_with("smtp.teste", 587, timeout=10)
    conexao = smtp.return_value.__enter__.return_value
    conexao.starttls.assert_called()
    conexao.login.assert_called_with("usuario", "segredo")


def test_falha_no_email_nao_desfaz_o_envio(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)

    with mock.patch("smtplib.SMTP", side_effect=OSError("sem conexão")):
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    assert client.get(f"/api/alunos/{envio['alunoId']}").get_json()["saldo"] == 100


def test_saldo_insuficiente_nao_envia_email(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)

    with mock.patch("smtplib.SMTP") as smtp:
        client.post("/api/transacoes", json={**envio, "valor": 5000}, headers=cabecalho)

    smtp.assert_not_called()


def test_falha_na_gravacao_nao_envia_email(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)

    def falhar(*_):
        raise IntegrityError("insert", {}, Exception("falha simulada"))

    event.listen(EnvioMoeda, "before_insert", falhar)
    try:
        with mock.patch("smtplib.SMTP") as smtp:
            resp = client.post("/api/transacoes", json=envio, headers=cabecalho)
    finally:
        event.remove(EnvioMoeda, "before_insert", falhar)

    assert resp.status_code == 409
    smtp.assert_not_called()


def test_sem_servidor_configurado_nao_abre_conexao(client, entrar):
    envio, cabecalho = _envio(client, entrar)

    with mock.patch("smtplib.SMTP") as smtp:
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    smtp.assert_not_called()


def test_tenta_de_novo_quando_o_servidor_limita_os_envios(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)
    limite = smtplib.SMTPDataError(550, b"Too many emails per second")

    with mock.patch("smtplib.SMTP") as smtp, mock.patch("time.sleep") as espera:
        conexao = smtp.return_value.__enter__.return_value
        conexao.send_message.side_effect = [None, limite, None]
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    assert conexao.send_message.call_count == 3
    espera.assert_called_once()


def test_desiste_depois_de_varias_recusas_sem_desfazer_o_envio(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)
    limite = smtplib.SMTPDataError(550, b"Too many emails per second")

    with mock.patch("smtplib.SMTP") as smtp, mock.patch("time.sleep"):
        conexao = smtp.return_value.__enter__.return_value
        conexao.send_message.side_effect = limite
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    assert conexao.send_message.call_count == 8  # 4 tentativas para cada e-mail
    assert client.get(f"/api/alunos/{envio['alunoId']}").get_json()["saldo"] == 100


def test_fora_dos_testes_a_requisicao_nao_espera_o_email(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)
    client.application.testing = False
    liberar = threading.Event()
    entregues = threading.Semaphore(0)

    def entregar(_mensagem):
        assert liberar.wait(timeout=5)
        entregues.release()

    with mock.patch("smtplib.SMTP") as smtp:
        smtp.return_value.__enter__.return_value.send_message.side_effect = entregar
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

        # A resposta chegou com o servidor de e-mail ainda ocupado.
        assert resp.status_code == 201
        assert not liberar.is_set()

        liberar.set()
        assert entregues.acquire(timeout=5)
        assert entregues.acquire(timeout=5)


def _configurar_api(client):
    client.application.config.update(MAILTRAP_API_TOKEN="token-teste", MAILTRAP_INBOX_ID="123")


def _requisicoes(urlopen):
    """As requisições feitas à API, como (requisição, corpo JSON)."""
    return [(c.args[0], json.loads(c.args[0].data)) for c in urlopen.call_args_list]


def _limite_da_api(cabecalhos=None):
    return urllib.error.HTTPError(
        "https://api", 429, "Too Many Requests", cabecalhos or {}, io.BytesIO()
    )


def test_com_token_da_api_envia_por_http_e_nao_por_smtp(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_smtp(client)
    _configurar_api(client)

    with mock.patch("urllib.request.urlopen") as urlopen, mock.patch("smtplib.SMTP") as smtp:
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    smtp.assert_not_called()
    requisicoes = _requisicoes(urlopen)
    assert [corpo["to"] for _, corpo in requisicoes] == [
        [{"email": "carla@puc.br"}],
        [{"email": "ana@gmail.com"}],
    ]

    requisicao, corpo = requisicoes[1]
    assert requisicao.full_url == "https://sandbox.api.mailtrap.io/api/send/123"
    assert requisicao.get_method() == "POST"
    assert requisicao.get_header("Api-token") == "token-teste"
    assert corpo["subject"] == "Você recebeu moedas!"
    assert "Professor: Carla" in corpo["text"]
    assert "html" not in corpo
    assert urlopen.call_args.kwargs["timeout"] == 10


def test_api_tenta_de_novo_quando_limita_os_envios(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_api(client)

    with mock.patch("urllib.request.urlopen") as urlopen, mock.patch("time.sleep") as espera:
        urlopen.side_effect = [mock.MagicMock(), _limite_da_api(), mock.MagicMock()]
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    assert urlopen.call_count == 3
    espera.assert_called_once_with(5)


def test_api_espera_atravessar_a_janela_de_limite_antes_de_desistir(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_api(client)

    with mock.patch("urllib.request.urlopen") as urlopen, mock.patch("time.sleep") as espera:
        urlopen.side_effect = [mock.MagicMock()] + [_limite_da_api()] * 3 + [mock.MagicMock()]
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    assert urlopen.call_count == 5  # o segundo e-mail saiu na quarta tentativa
    # O Mailtrap conta o limite em janelas de 10 s: as esperas somadas passam disso.
    assert sum(c.args[0] for c in espera.call_args_list) > 10


def test_api_respeita_o_retry_after(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_api(client)

    with mock.patch("urllib.request.urlopen") as urlopen, mock.patch("time.sleep") as espera:
        urlopen.side_effect = [
            mock.MagicMock(),
            _limite_da_api({"Retry-After": "8"}),
            mock.MagicMock(),
        ]
        client.post("/api/transacoes", json=envio, headers=cabecalho)

    espera.assert_called_once_with(8)


def test_falha_na_api_nao_desfaz_o_envio_nem_repete(client, entrar):
    envio, cabecalho = _envio(client, entrar)
    _configurar_api(client)
    recusa = urllib.error.HTTPError("https://api", 401, "Unauthorized", {}, io.BytesIO())

    with mock.patch("urllib.request.urlopen", side_effect=recusa) as urlopen:
        resp = client.post("/api/transacoes", json=envio, headers=cabecalho)

    assert resp.status_code == 201
    assert urlopen.call_count == 2  # uma tentativa para cada e-mail
    assert client.get(f"/api/alunos/{envio['alunoId']}").get_json()["saldo"] == 100
