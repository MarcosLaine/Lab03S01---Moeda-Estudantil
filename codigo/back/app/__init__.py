"""Fábrica da aplicação Flask (arquitetura MVC em camadas).

Monta a app, inicializa o banco (SQLite), libera CORS para o front em dev,
registra os blueprints (autenticação, alunos, professores, empresas, instituições,
transações, vantagens e trocas), converte os erros
dos services em respostas JSON e semeia as instituições de ensino
pré-cadastradas quando a base ainda está vazia.

Camadas: controllers (HTTP) -> services (regras) -> repositories (banco) -> models.
"""
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from app.extensions import db
from app.services.erros import ErroDeNegocio

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))


def create_app():
    app = Flask(__name__)

    # DATABASE_URL permite apontar para outra base — os testes usam SQLite em
    # memória para não recriar (e apagar) o banco de desenvolvimento.
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, "..", "moedas.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", f"sqlite:///{db_path}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JSON_AS_ASCII"] = False

    # Pasta das fotos das vantagens; os testes usam uma pasta temporária.
    app.config["UPLOAD_FOLDER"] = os.environ.get("UPLOAD_FOLDER") or os.path.join(
        basedir, "..", "uploads"
    )
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # limite de 5 MB por requisição

    # Chave que assina os tokens de login. Em produção defina SECRET_KEY no .env.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or "dev-moeda-estudantil-troque-esta-chave"

    # E-mail. As credenciais vêm do ambiente (.env fora do git). Com o token da
    # API do Mailtrap os e-mails vão por HTTP (produção, sem SMTP); senão vão
    # pelo servidor SMTP de MAIL_HOST; sem nenhum dos dois, só ficam no log.
    app.config["MAILTRAP_API_TOKEN"] = os.environ.get("MAILTRAP_API_TOKEN", "")
    app.config["MAILTRAP_INBOX_ID"] = os.environ.get("MAILTRAP_INBOX_ID", "")
    app.config["MAIL_HOST"] = os.environ.get("MAIL_HOST", "")
    app.config["MAIL_PORT"] = int(os.environ.get("MAIL_PORT", "587"))
    app.config["MAIL_USER"] = os.environ.get("MAIL_USER", "")
    app.config["MAIL_PASSWORD"] = os.environ.get("MAIL_PASSWORD", "")
    app.config["MAIL_FROM"] = os.environ.get("MAIL_FROM", "nao-responda@moeda.local")
    app.config["MAIL_USE_TLS"] = os.environ.get("MAIL_USE_TLS", "true").lower() == "true"

    db.init_app(app)

    # Libera a origem do front (Vite) em desenvolvimento. O header Authorization
    # precisa ser aceito para o token de sessão chegar à API.
    frontend_origin = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")
    CORS(
        app,
        resources={r"/api/*": {"origins": frontend_origin}},
        allow_headers=["Content-Type", "Authorization"],
    )

    from app.controllers.aluno_controller import aluno_bp
    from app.controllers.auth_controller import auth_bp
    from app.controllers.empresa_controller import empresa_bp
    from app.controllers.instituicao_controller import instituicao_bp
    from app.controllers.professor_controller import professor_bp
    from app.controllers.transacao_controller import transacao_bp
    from app.controllers.troca_controller import troca_bp
    from app.controllers.vantagem_controller import vantagem_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(aluno_bp)
    app.register_blueprint(empresa_bp)
    app.register_blueprint(instituicao_bp)
    app.register_blueprint(professor_bp)
    app.register_blueprint(transacao_bp)
    app.register_blueprint(troca_bp)
    app.register_blueprint(vantagem_bp)

    # Usada pelo health check do Railway: o deploy só recebe tráfego depois
    # que a app subiu e o banco respondeu.
    @app.get("/api/saude")
    def saude():
        db.session.execute(db.text("SELECT 1"))
        return jsonify({"status": "ok"})

    # Fotos das vantagens: ficam fora do git e são servidas em /uploads/<nome>.
    @app.get("/uploads/<nome>")
    def obter_foto(nome):
        return send_from_directory(app.config["UPLOAD_FOLDER"], nome)

    # Os services lançam ErroDeNegocio; aqui ele vira {"erro", "campos"} + status.
    @app.errorhandler(ErroDeNegocio)
    def erro_de_negocio(erro):
        return jsonify(erro.to_dict()), erro.status

    @app.errorhandler(413)
    def arquivo_grande_demais(_erro):
        corpo = {"erro": "Arquivo grande demais.", "campos": {"foto": "Envie uma imagem de até 5 MB"}}
        return jsonify(corpo), 413

    # Cria as tabelas que ainda não existem e preserva os dados já gravados.
    with app.app_context():
        from app import models  # noqa: F401  (registra as tabelas no metadata)
        from app.seed import seed_data

        db.create_all()
        seed_data()

    return app