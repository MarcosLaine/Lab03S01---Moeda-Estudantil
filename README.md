# 🏷️ Sistema de Moeda Estudantil 👨‍💻

Pretende-se desenvolver um sistema para estimular o reconhecimento do mérito estudantil por meio de uma moeda virtual. Essa moeda pode ser distribuída por professores aos seus alunos e trocada pelos alunos por produtos e descontos em empresas parceiras. Pretende-se desenvolver o sistema ao longo de três releases, a arquitetura usada será a padrão MVC e tudo será documentado por meio de diagramas de caso de uso, diagramas de classe e diagramas de componentes.

---

## 📚 Índice
- [Sobre o Projeto](#-sobre-o-projeto)
- [Funcionalidades Principais](#-funcionalidades-principais)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Arquitetura](#-arquitetura)
  - [Diagramas](#diagramas)
- [Estratégia de Acesso ao Banco de Dados](#-estratégia-de-acesso-ao-banco-de-dados)
- [Endpoints da API](#-endpoints-da-api)
- [Instalação e Execução](#-instalação-e-execução)
  - [Pré-requisitos](#pré-requisitos)
  - [Variáveis de Ambiente](#-variáveis-de-ambiente)
  - [Instalação de Dependências](#-instalação-de-dependências)
  - [Como Executar a Aplicação](#-como-executar-a-aplicação)
- [Implantação na Nuvem (Railway)](#-implantação-na-nuvem-railway)
- [Estrutura de Pastas](#-estrutura-de-pastas)
- [Testes](#-testes)
- [Documentações utilizadas](#-documentações-utilizadas)
- [Autores](#-autores)
- [Contribuição](#-contribuição)
- [Agradecimentos](#-agradecimentos)
- [Licença](#-licença)

---

## 📝 Sobre o Projeto

Projeto desenvolvido na disciplina de **Laboratório de Desenvolvimento de Software** do curso de Engenharia de Software da PUC Minas.

O sistema de moeda estudantil incentiva o reconhecimento do mérito dos alunos. Ele envolve três perfis de usuário:

- **Aluno:** se cadastra informando seus dados e sua instituição de ensino, recebe moedas dos professores e pode trocá-las por vantagens.
- **Professor:** recebe 1.000 moedas por semestre (acumulativas) e as distribui aos alunos, sempre informando o motivo do reconhecimento.
- **Empresa parceira:** se cadastra no sistema e oferece vantagens (produtos ou descontos) que podem ser resgatadas com moedas.

As instituições de ensino são pré-cadastradas. O desenvolvimento acontece em sprints, e cada sprint entrega uma parte do sistema junto com a documentação correspondente.

---

## ✨ Funcionalidades Principais

**Implementadas**

- 🔑 **Login por perfil:** aluno, professor e empresa entram com e-mail e senha e recebem um token (JWT) válido por 8 horas. Cada perfil vê apenas as próprias telas, e as rotas da API conferem o perfil do token.
- 📝 **Criar conta:** tela única de cadastro para aluno, professor e empresa parceira.
- 🎓 **CRUD de Aluno:** cadastro, listagem, edição e exclusão de alunos, com validação de CPF, e-mail e instituição de ensino.
- 🏢 **CRUD de Empresa Parceira:** cadastro, listagem, edição e exclusão de empresas, com validação de CNPJ e e-mail.
- 👨‍🏫 **CRUD de Professor:** cadastro, listagem, edição e exclusão de professores. Ao ser cadastrado, o professor recebe 1.000 moedas.
- 🏫 **Instituições de Ensino:** instituições pré-cadastradas automaticamente na primeira execução.
- 🪙 **Envio de moedas:** o professor logado envia moedas a um aluno da mesma instituição, com motivo obrigatório. O débito, o crédito e o registro da transação são gravados de forma atômica.
- 📄 **Extrato:** o usuário logado consulta o próprio saldo e as próprias transações: o professor vê os envios realizados, e o aluno vê as moedas recebidas e as trocas.
- 🎁 **Cadastro de vantagens:** a empresa logada cadastra, edita e remove as próprias vantagens, com nome, descrição, custo em moedas e foto opcional (PNG, JPG ou WEBP, até 5 MB).
- 🛍️ **Listagem de vantagens:** o aluno logado vê o catálogo de todas as empresas, com foto, descrição e custo, e se o seu saldo é suficiente para cada uma.
- 🔄 **Troca de vantagens:** o aluno logado troca moedas por uma vantagem do catálogo, desde que tenha saldo suficiente. O sistema debita o saldo e gera um código de cupom único (formato `ABCD-2345`), mostrado na tela e enviado por e-mail.
- 📱 **QR Code do cupom:** o código do cupom também é representado como QR Code, exibido na tela logo após a troca e embutido nos e-mails do aluno e da empresa. O QR Code guarda o próprio código, então a empresa pode lê-lo com a câmera do celular em vez de digitá-lo.
- 🧾 **Conferência das trocas:** a empresa logada vê as trocas das próprias vantagens e busca pelo código que o aluno apresenta ao retirar o benefício.
- 📨 **Notificações por e-mail:** a cada envio, o professor recebe uma confirmação e o aluno recebe um aviso. A cada troca, o aluno recebe o cupom e a empresa recebe a conferência, as duas com o mesmo código e o mesmo QR Code. Cada mensagem tem o seu template. Os e-mails saem pela API HTTP do Mailtrap (em produção) ou por SMTP (localmente).
- ☁️ **Implantação na nuvem:** front-end e back-end publicados no Railway, com o banco e as fotos em um volume persistente.
- 🔐 **Senhas protegidas:** as senhas são armazenadas apenas como hash.

**Planejadas (próximas sprints)**

- 🗓️ Crédito de 1.000 moedas a cada semestre para os professores.

---

## 🛠 Tecnologias Utilizadas

### 💻 Front-end

* **Biblioteca:** React 19.1
* **Linguagem:** JavaScript (ES6+)
* **Estilização:** CSS puro
* **Build Tool:** Vite 7.1

### 🖥️ Back-end

* **Linguagem:** Python 3.11+
* **Framework:** Flask 3.0
* **Banco de Dados:** SQLite
* **ORM:** SQLAlchemy 2 (via Flask-SQLAlchemy 3.1)
* **CORS:** Flask-Cors 4.0
* **Autenticação:** PyJWT 2.13 (token assinado com `SECRET_KEY`)
* **QR Code:** segno 1.6
* **Servidor WSGI (produção):** Gunicorn 23
* **Testes:** pytest 8.3

---

## 🏗 Arquitetura

O sistema segue a arquitetura **MVC**, com o back-end e o front-end separados e comunicando-se por uma **API REST** em JSON.

- **View** (`codigo/front`): aplicação React que consome a API e exibe as telas de cadastro e listagem.
- **Controller** (`codigo/back/app/controllers`): um *blueprint* do Flask por recurso (autenticação, alunos, professores, empresas, instituições, transações e vantagens). Só recebe a requisição HTTP, chama o service e devolve JSON. As rotas protegidas usam o decorador `exige_perfil` (`app/autenticacao.py`), que lê o token do header `Authorization`, carrega o usuário logado e recusa perfis sem acesso.
- **Model** (`codigo/back/app/models`): classes que representam as entidades do domínio e são mapeadas para tabelas do banco pelo ORM.

No back-end, entre o controller e o model, há mais duas camadas:

- **Service** (`codigo/back/app/services`): concentra as regras de negócio e as validações (campos obrigatórios, CPF, CNPJ, e-mail único entre os perfis, instituição existente). Quando algo está errado, lança um erro de negócio (`DadosInvalidos`, `NaoAutenticado`, `AcessoNegado`, `NaoEncontrado` ou `Conflito`), que a aplicação converte em uma resposta JSON com o status HTTP correspondente (400, 401, 403, 404 ou 409).
- **Repository** (`codigo/back/app/repositories`): único ponto de acesso ao banco. Faz as consultas, grava e remove as entidades e controla a transação. Os services não usam o SQLAlchemy diretamente.

Com essa separação, o controller não conhece regra de negócio, o service não conhece HTTP nem SQL, e as regras podem ser testadas sem banco, trocando o repositório por um falso.

Fluxo de uma requisição:

```
Tela React  ->  fetch (src/api.js)  ->  Controller  ->  Service  ->  Repository  ->  Model (SQLAlchemy)  ->  SQLite
```

### Diagramas

| Diagrama | Arquivo |
| :--- | :--- |
| Casos de uso | [`docs/caso_de_uso.png`](docs/caso_de_uso.png) |
| Classes | [`docs/diagrama_de_classe.png`](docs/diagrama_de_classe.png) |
| Componentes | [`docs/diagrama_de_componentes.png`](docs/diagrama_de_componentes.png) |
| Implantação | [`docs/diagrama_de_implantacao.png`](docs/diagrama_de_implantacao.png) |
| Comunicação | [`docs/diagrama_de_comunicacao.png`](docs/diagrama_de_comunicacao.png) |
| Sequência geral | [`docs/diagrama_de_sequencia_geral.png`](docs/diagrama_de_sequencia_geral.png) |
| Sequência: enviar moedas | [`docs/diagrama_de_sequencia_envio_de_moedas.png`](docs/diagrama_de_sequencia_envio_de_moedas.png) |
| Sequência: consultar extrato | [`docs/diagrama_de_sequencia_consultar_extrato.png`](docs/diagrama_de_sequencia_consultar_extrato.png) |
| Sequência: cadastrar vantagem | [`docs/diagrama_de_sequencia_cadastro_de_vantagem.png`](docs/diagrama_de_sequencia_cadastro_de_vantagem.png) |
| Sequência: listar vantagens | [`docs/diagrama_de_sequencia_listar_vantagens.png`](docs/diagrama_de_sequencia_listar_vantagens.png) |
| Modelo Entidade-Relacionamento | [`docs/modelo-er.png`](docs/modelo-er.png) (script SQL comentado em [`docs/modelo-er.sql`](docs/modelo-er.sql)) |

As histórias de usuário estão em [`docs/historias-de-usuario.md`](docs/historias-de-usuario.md).

---

## 💾 Estratégia de Acesso ao Banco de Dados

O grupo escolheu usar um **ORM (Object-Relational Mapping)**, o **SQLAlchemy**, integrado ao Flask pelo **Flask-SQLAlchemy**.

**Por que ORM e não DAO com SQL manual**

- Cada classe do domínio (`Aluno`, `EmpresaParceira`, `InstituicaoEnsino`) é mapeada diretamente para uma tabela, sem escrever SQL para as operações básicas de CRUD.
- As tabelas são criadas automaticamente a partir dos models na inicialização (`db.create_all()`), o que mantém o código e o banco sempre consistentes.
- As consultas são feitas com objetos Python (`Aluno.query.filter(Aluno.cpf == cpf)`), o que evita erros de digitação em SQL e protege contra SQL injection.
- O grupo já tinha experiência com essa abordagem em projetos anteriores, o que acelera o desenvolvimento.

**Como está organizado**

- `app/extensions.py`: instância única do `SQLAlchemy`, compartilhada por toda a aplicação.
- `app/models/`: as entidades persistentes. Cada model herda de `db.Model` e declara suas colunas, chaves e relacionamentos.
- `app/repositories/`: um repositório por entidade (`AlunoRepository`, `EmpresaRepository`, `InstituicaoRepository`, `ProfessorRepository`, `TransacaoRepository`, `UsuarioRepository`, `VantagemRepository`), todos herdando de `BaseRepository`, que implementa buscar por id, salvar e remover. Os repositórios também fazem as consultas de unicidade (`login_em_uso`, `cpf_em_uso`, `cnpj_em_uso`).
- `app/__init__.py`: configura a conexão (`SQLALCHEMY_DATABASE_URI`), cria as tabelas e cadastra as instituições iniciais (`app/seed.py`).

**Mapeamento da herança**

`Aluno`, `Professor` e `EmpresaParceira` herdam de `Usuario`. Foi usada a estratégia **joined table** (uma tabela por subtipo): a tabela `usuarios` guarda o login (que é o próprio e-mail do usuário), o hash da senha e o tipo do usuário, e cada perfil tem a sua própria tabela, cuja chave primária também é chave estrangeira para `usuarios.id`. Assim o e-mail é único entre todos os perfis, e cada tabela guarda apenas os campos do seu perfil.

`EnvioMoeda` e `TrocaVantagem` herdam de `Transacao` da mesma forma. A tabela `transacoes` guarda o tipo, o valor, a data e o aluno, que participa de toda transação. Assim o extrato do aluno é uma única consulta que traz os dois tipos, e o extrato não precisa de uma entidade própria.

**Atomicidade do envio de moedas**

O débito do professor, o crédito do aluno e o registro do `EnvioMoeda` são gravados no mesmo `commit`. Se a gravação falhar, é feito `rollback` e nenhuma das alterações é persistida. Os e-mails só são enviados depois do `commit`, em segundo plano, para a tela não ficar esperando o servidor de e-mail. Uma falha no envio não desfaz a transação e fica registrada apenas no log do back-end.

**Atomicidade da troca de vantagens**

A troca segue a mesma regra: o débito do aluno e o registro da `TrocaVantagem` vão no mesmo `commit`, e os e-mails do cupom e da conferência só saem depois dele. O valor pago fica guardado na troca, então uma mudança posterior no preço da vantagem não altera o histórico. Uma vantagem que já foi trocada não pode ser removida.

**Banco de dados**

O banco é o **SQLite**, gravado no arquivo `codigo/back/moedas.db`. Ele não precisa de instalação nem de servidor, o que simplifica a configuração do ambiente de cada integrante. O arquivo não é versionado e é criado automaticamente na primeira execução. Como o acesso passa pelo ORM, trocar para outro banco (por exemplo, PostgreSQL) exige apenas mudar a variável `DATABASE_URL`.

O projeto não usa migrações: `db.create_all()` só cria as tabelas que ainda não existem. Depois de uma mudança em uma tabela já existente, apague o `moedas.db` local para que ele seja recriado. Isso é necessário ao atualizar para a versão com a troca de vantagens, que acrescentou a coluna `vantagem_id` em `trocas_vantagem`.

As fotos das vantagens não ficam no banco: a tabela `vantagens` guarda só o nome do arquivo, salvo com um nome aleatório na pasta `codigo/back/uploads/` (fora do git) e servido em `http://localhost:5000/uploads/<nome>`.

O modelo completo, incluindo o que está planejado para as próximas sprints, está em [`docs/modelo-er.png`](docs/modelo-er.png).

---

## 🔌 Endpoints da API

URL base: `http://localhost:5000/api`

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `POST` | `/auth/login` | Entra com e-mail e senha e devolve o token e o perfil |
| `GET` | `/auth/eu` 🔒 | Perfil do usuário logado, com o saldo atualizado |
| `GET` | `/alunos` | Lista os alunos |
| `GET` | `/alunos/{id}` | Busca um aluno |
| `POST` | `/alunos` | Cadastra um aluno |
| `PUT` | `/alunos/{id}` | Atualiza um aluno (senha opcional) |
| `DELETE` | `/alunos/{id}` | Remove um aluno sem transações |
| `GET` | `/empresas` | Lista as empresas parceiras |
| `GET` | `/empresas/{id}` | Busca uma empresa parceira |
| `POST` | `/empresas` | Cadastra uma empresa parceira |
| `PUT` | `/empresas/{id}` | Atualiza uma empresa parceira (senha opcional) |
| `DELETE` | `/empresas/{id}` | Remove uma empresa parceira |
| `GET` | `/instituicoes` | Lista as instituições de ensino |
| `GET` | `/instituicoes/{id}` | Busca uma instituição |
| `POST` | `/instituicoes` | Cadastra uma instituição |
| `PUT` | `/instituicoes/{id}` | Atualiza uma instituição |
| `DELETE` | `/instituicoes/{id}` | Remove uma instituição sem alunos ou professores vinculados |
| `GET` | `/professores` | Lista os professores |
| `GET` | `/professores/{id}` | Busca um professor |
| `POST` | `/professores` | Cadastra um professor, que recebe 1.000 moedas |
| `PUT` | `/professores/{id}` | Atualiza um professor (senha opcional) |
| `DELETE` | `/professores/{id}` | Remove um professor que ainda não enviou moedas |
| `POST` | `/transacoes` 🔒 professor | Envia moedas do professor logado para um aluno |
| `GET` | `/transacoes/extrato` 🔒 aluno ou professor | Saldo e transações do usuário logado |
| `GET` | `/vantagens` 🔒 aluno | Catálogo com as vantagens de todas as empresas |
| `GET` | `/vantagens/minhas` 🔒 empresa | Vantagens da empresa logada |
| `POST` | `/vantagens` 🔒 empresa | Cadastra uma vantagem (`multipart/form-data`, foto opcional) |
| `PUT` | `/vantagens/{id}` 🔒 empresa | Atualiza uma vantagem da empresa logada (sem foto nova, mantém a atual) |
| `DELETE` | `/vantagens/{id}` 🔒 empresa | Remove uma vantagem da empresa logada que ainda não foi trocada |
| `POST` | `/trocas` 🔒 aluno | Troca moedas pela vantagem `{"vantagemId": 1}` e devolve o código do cupom e o QR Code (`qrCode`, imagem PNG em data URI) |
| `GET` | `/trocas` 🔒 empresa | Trocas das vantagens da empresa logada, para conferir os cupons |
| `GET` | `/saude` | Confere se a API e o banco estão respondendo (health check do Railway) |

As rotas marcadas com 🔒 exigem o header `Authorization: Bearer <token>`, obtido no login. Sem token, ou com um token vencido, a resposta é `401`; com um perfil sem acesso, é `403`.

Em caso de erro, a API responde com `{"erro": "mensagem"}` e, quando há campos inválidos, `{"erro": "...", "campos": {"campo": "mensagem"}}`. Exemplos de corpo das requisições estão em [`JSONTESTES.txt`](JSONTESTES.txt).

---

## 🔧 Instalação e Execução

### Pré-requisitos

* **Python:** versão 3.11 ou superior (back-end)
* **Node.js:** versão 18 ou superior, com npm (front-end)
* **Git**

### 🔑 Variáveis de Ambiente

Nenhuma variável é obrigatória para rodar localmente. Os valores padrão já funcionam, mas os e-mails só são enviados com `MAILTRAP_API_TOKEN` ou `MAIL_HOST` configurado.

**Back-end** (opcional, em `codigo/back/.env`, veja `codigo/back/.env.example`). O `.env` não é versionado, então as credenciais ficam fora do repositório:

| Variável | Descrição | Padrão |
| :--- | :--- | :--- |
| `DATABASE_URL` | URL de conexão do banco | SQLite em `codigo/back/moedas.db` |
| `FRONTEND_ORIGIN` | Origem liberada no CORS | `http://localhost:5173` |
| `SECRET_KEY` | Chave que assina os tokens de login | Chave fixa de desenvolvimento |
| `UPLOAD_FOLDER` | Pasta das fotos das vantagens | `codigo/back/uploads` |
| `MAILTRAP_API_TOKEN` | Token da API do Mailtrap. Quando preenchido, os e-mails vão por HTTP, e não por SMTP | Vazio |
| `MAILTRAP_INBOX_ID` | Número da caixa de teste (inbox) do Mailtrap | Vazio |
| `MAIL_HOST` | Servidor SMTP (por exemplo, o do Mailtrap), usado sem `MAILTRAP_API_TOKEN` | Vazio (e-mails não são enviados) |
| `MAIL_PORT` | Porta do servidor SMTP | `587` |
| `MAIL_USER` | Usuário do SMTP | Vazio |
| `MAIL_PASSWORD` | Senha do SMTP | Vazio |
| `MAIL_FROM` | Remetente dos e-mails | `nao-responda@moeda.local` |
| `MAIL_USE_TLS` | Usa STARTTLS (`true` ou `false`) | `true` |

**Front-end** (opcional, em `codigo/front/.env.local`, veja `codigo/front/.env.example`):

| Variável | Descrição | Padrão |
| :--- | :--- | :--- |
| `VITE_API_URL` | URL base da API | `http://localhost:5000/api` |

### 📦 Instalação de Dependências

**Back-end**

```bash
cd codigo/back
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Front-end**

```bash
cd codigo/front
npm install
```

### ⚡ Como Executar a Aplicação

Use dois terminais.

**Terminal 1: Back-end (Flask)**

```bash
cd codigo/back
source venv/bin/activate        # Windows: venv\Scripts\activate
python run.py
```

A API sobe em `http://localhost:5000`. Na primeira execução o banco `moedas.db` é criado e as instituições de ensino são cadastradas.

Para ter dados prontos para testar ou apresentar, rode uma vez, com o back-end parado ou rodando:

```bash
python seed_demo.py
```

O comando cria duas empresas com vantagens, dois professores, três alunos, alguns envios de moedas e uma troca, sem enviar e-mails. Todos os usuários usam a senha `senha123`:

| Perfil | E-mails |
| :--- | :--- |
| Empresa | `livraria@demo.com`, `cantina@demo.com` |
| Professor | `carla@demo.com` (PUC Minas), `rui@demo.com` (UFMG) |
| Aluno | `ana@demo.com`, `bruno@demo.com` (PUC Minas), `clara@demo.com` (UFMG) |

Se os dados já existirem, o comando não faz nada; para recriá-los, apague o `moedas.db`.

**Terminal 2: Front-end (React, Vite)**

```bash
cd codigo/front
npm run dev
```

Acesse `http://localhost:5173` no navegador.

> **macOS:** o Receptor AirPlay também usa a porta 5000, e o navegador pode acabar falando com ele em vez do Flask, mostrando "Não foi possível conectar ao servidor". Desative o Receptor AirPlay nos Ajustes do Sistema ou crie `codigo/front/.env.local` com `VITE_API_URL=http://127.0.0.1:5000/api`.

---

## ☁️ Implantação na Nuvem (Railway)

A aplicação roda no [Railway](https://railway.com) em dois serviços do mesmo projeto, criados a partir deste repositório. A arquitetura está no [diagrama de implantação](docs/diagrama_de_implantacao.png). [URL] : (front-production-931d44d7.up.railway.app)

- **Back-end:** Flask servido pelo Gunicorn. O banco SQLite e as fotos das vantagens ficam em um volume montado em `/data`, que sobrevive a deploys e reinícios.
- **Front-end:** o build estático do Vite (`dist/`), servido pelo Caddy.
- **E-mails:** o Railway bloqueia SMTP nos planos gratuitos, então em produção os e-mails saem pela API HTTP do Mailtrap.

Cada pasta tem um `railway.json` com o comando de inicialização, o health check e os caminhos que disparam um novo deploy. O Gunicorn roda com um único processo (e quatro threads) porque o SQLite aceita uma escrita por vez e a fila de e-mails fica na memória do processo.

### Back-end

1. No projeto, **New > GitHub Repo** e escolha este repositório.
2. Em **Settings**:
   - **Root Directory:** `/codigo/back`
   - **Config file path:** `/codigo/back/railway.json`
   - **Networking > Generate Domain** para criar a URL pública.
3. Clique com o botão direito no serviço, **Attach volume**, e monte em `/data`.
4. Em **Variables**:

| Variável | Valor |
| :--- | :--- |
| `DATABASE_URL` | `sqlite:////data/moedas.db` |
| `UPLOAD_FOLDER` | `/data/uploads` |
| `SECRET_KEY` | Um valor longo e aleatório (por exemplo, `python -c "import secrets; print(secrets.token_hex(32))"`) |
| `FRONTEND_ORIGIN` | `https://${{front.RAILWAY_PUBLIC_DOMAIN}}` (troque `front` pelo nome do serviço do front-end) |
| `MAILTRAP_API_TOKEN` | Token da API do Mailtrap |
| `MAILTRAP_INBOX_ID` | Número da caixa de teste do Mailtrap |

### Front-end

1. No mesmo projeto, **New > GitHub Repo** com o mesmo repositório.
2. Em **Settings**:
   - **Root Directory:** `/codigo/front`
   - **Config file path:** `/codigo/front/railway.json`
   - **Networking > Generate Domain**.
3. Em **Variables**, `VITE_API_URL` = `https://${{back.RAILWAY_PUBLIC_DOMAIN}}/api` (troque `back` pelo nome do serviço do back-end). A variável é lida no build, então um novo valor exige um novo deploy.

### Dados de demonstração

Com o back-end no ar, abra um terminal dentro do serviço e rode o mesmo script do ambiente local:

```bash
railway ssh --service back
python seed_demo.py
```

---

## 📂 Estrutura de Pastas

```
.
├── README.md
├── JSONTESTES.txt                 # 🧪 Exemplos de JSON para testar a API.
├── contribuicoes/                 # 📝 Registro semanal das contribuições.
├── docs/                          # 📚 Diagramas e documentação.
│   ├── caso_de_uso.puml / .png
│   ├── diagrama_de_classe.puml / .png
│   ├── diagrama_de_componentes.puml / .png
│   ├── diagrama_de_implantacao.puml / .png
│   ├── diagrama_de_comunicacao.puml / .png
│   ├── diagrama_de_sequencia_*.puml / .png   # Um por caso de uso.
│   ├── modelo-er.puml / .png / .sql
│   └── historias-de-usuario.md
│
└── codigo/
    ├── back/                      # 🖥️ API Flask
    │   ├── run.py                 # 🚀 Ponto de entrada do back-end.
    │   ├── seed_demo.py           # 🧪 Dados de demonstração (python seed_demo.py).
    │   ├── requirements.txt       # 📦 Dependências Python.
    │   ├── railway.json           # ☁️ Deploy no Railway (Gunicorn e health check).
    │   ├── app/
    │   │   ├── __init__.py        # ⚙️ Criação da aplicação, banco e CORS.
    │   │   ├── extensions.py      # 🗄️ Instância do SQLAlchemy.
    │   │   ├── seed.py            # 🌱 Instituições de ensino iniciais.
    │   │   ├── validacao.py       # ✅ Funções de validação.
    │   │   ├── autenticacao.py    # 🔑 Token de login e controle de acesso por perfil.
    │   │   ├── controllers/       # 🎮 Endpoints REST (blueprints).
    │   │   ├── services/          # 🧠 Regras de negócio e erros de negócio.
    │   │   ├── repositories/      # 🗃️ Acesso ao banco de dados.
    │   │   ├── models/            # 🧬 Entidades persistentes (ORM).
    │   │   └── templates/email/   # 📨 Templates dos e-mails.
    │   ├── uploads/               # 🖼️ Fotos das vantagens (criada sozinha, fora do git).
    │   └── tests/                 # 🧪 Testes automatizados (pytest).
    │
    └── front/                     # 💻 Aplicação React
        ├── index.html
        ├── package.json
        ├── vite.config.js
        ├── railway.json           # ☁️ Deploy no Railway.
        └── src/
            ├── main.jsx           # 🚀 Ponto de entrada do React.
            ├── App.jsx            # 🧭 Abas de cada perfil e login/logout.
            ├── api.js             # 🔌 Chamadas HTTP para a API (com o token).
            ├── sessao.js          # 🔑 Sessão do usuário logado.
            ├── formatacao.js      # 🛠️ Formatação de CPF e CNPJ.
            ├── styles.css         # 🎨 Estilos globais.
            ├── components/        # 🧱 Componentes reutilizáveis.
            └── pages/             # 📄 Telas de login, cadastro, envio, extrato e vantagens.
```

---

## 🧪 Testes

Os testes automatizados do back-end usam **pytest** e rodam em um banco SQLite em memória, sem afetar o `moedas.db`.

```bash
cd codigo/back
source venv/bin/activate
python -m pytest
```

Eles cobrem o login (token, senha errada, token vencido e perfis sem acesso), o CRUD completo de aluno, professor, empresa parceira e instituição de ensino, a validação de campos obrigatórios, CPF e CNPJ, e as regras de unicidade (e-mail único entre todos os perfis, CPF, CNPJ e nome da instituição). Também cobrem o envio de moedas (saldo insuficiente, atomicidade e validações), o extrato de professor e aluno, o cadastro, a edição e a exclusão de vantagens (validações, foto opcional, limite de tamanho e acesso só às vantagens da própria empresa), o catálogo do aluno, a troca de vantagens (saldo insuficiente, atomicidade, código único, conferência pela empresa e bloqueio da exclusão de vantagem trocada) e os e-mails (template de cada destinatário, o mesmo código e o mesmo QR Code no cupom e na conferência, a versão HTML com a imagem embutida, o envio pela API do Mailtrap ou por SMTP e as falhas no envio), sem enviar mensagens de verdade. As fotos enviadas nos testes vão para uma pasta temporária. Os testes de `tests/test_services.py` exercitam a camada de serviço sem banco, usando repositórios falsos.

---

## 🔗 Documentações utilizadas

* 📖 **Back-end:** [Documentação Oficial do **Flask**](https://flask.palletsprojects.com/)
* 📖 **ORM:** [Documentação do **Flask-SQLAlchemy**](https://flask-sqlalchemy.readthedocs.io/) e do [**SQLAlchemy**](https://docs.sqlalchemy.org/)
* 📖 **Front-end:** [Documentação Oficial do **React**](https://react.dev/reference/react)
* 📖 **Build Tool:** [Guia de Configuração do **Vite**](https://vitejs.dev/config/)
* 📖 **Diagramas:** [Documentação do **PlantUML**](https://plantuml.com/)
* 📖 **Guia de Estilo:** [**Conventional Commits** (Padrão de Mensagens)](https://www.conventionalcommits.org/en/v1.0.0/)

---

## 👥 Autores

| 👤 Nome | 🖼️ Foto | :octocat: GitHub |
|---------|----------|-----------------|
| Lucas Gonçalves dos Santos | <div align="center"><img src="https://github.com/devglucas.png" width="70px" height="70px"></div> | <div align="center"><a href="https://github.com/devglucas"><img src="https://joaopauloaramuni.github.io/image/github6.png" width="50px" height="50px"></a></div> |
| João Victor | <div align="center"><img src="https://github.com/jaofr.png" width="70px" height="70px"></div> | <div align="center"><a href="https://github.com/jaofr"><img src="https://joaopauloaramuni.github.io/image/github6.png" width="50px" height="50px"></a></div> |

---

## 🤝 Contribuição
Guia para contribuições ao projeto.

1.  Faça um `fork` do projeto.
2.  Crie uma branch para sua feature (`git checkout -b feature/minha-feature`).
3. Commit suas mudanças (`git commit -m 'feat: Adiciona nova funcionalidade X'`). **(Utilize [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/))**
4.  Faça o `push` para a branch (`git push origin feature/minha-feature`).
5.  Abra um **Pull Request (PR)**.

---

## 🙏 Agradecimentos
Em ambiente acadêmico, citar fontes e inspirações é crucial (integridade acadêmica). Em ambiente profissional, mostra humildade e conexão com a comunidade.

Gostaria de agradecer aos seguintes canais e pessoas que foram fundamentais para o desenvolvimento deste projeto:

* [**Engenharia de Software PUC Minas**](https://www.instagram.com/engsoftwarepucminas/) - Pelo apoio institucional, estrutura acadêmica e fomento à inovação e boas práticas de engenharia.
* [**Prof. Dr. João Paulo Aramuni**](https://github.com/joaopauloaramuni) - Pelos valiosos ensinamentos sobre **Arquitetura de Software** e **Padrões de Projeto**.
* [**Fernanda Kipper**](https://www.instagram.com/kipper.dev/) - Pelos valiosos ensinamentos em **Desenvolvimento Web**, **DevOps** e melhores práticas em **Front-end**.
* [**Rodrigo Branas**](https://branas.io/) - Pela didática excepcional em **Clean Architecture** e **Clean Code**.
* [**Código Fonte TV**](https://codigofonte.tv/) - Pelo vasto conteúdo e cobertura de notícias, tutoriais e apoio à comunidade de **Desenvolvimento Web**.

---

## 📄 Licença

Este projeto é distribuído sob a **[Licença MIT](https://github.com/joaopauloaramuni/laboratorio-de-desenvolvimento-de-software/blob/main/LICENSE)**.

---
