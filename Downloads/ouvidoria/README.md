# Sistema de Ouvidoria — fala.br + SEI + IA

Automação do fluxo de manifestações: consulta, resposta com IA e registro de tramitações.

---

## Pré-requisitos

- Python 3.10+
- Credenciais da API fala.br (token Bearer)
- Credenciais do SEI Web Services v4.0 (chave de acesso)
- Chave da API Anthropic (Claude)

---

## Instalação

```bash
# 1. Clone / copie o projeto
cd ouvidoria

# 2. Crie o ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure as variáveis de ambiente
cp .env.exemplo .env
# Edite o .env com suas credenciais reais

# 5. Inicie o sistema
cd backend
python main.py
```

Acesse: **http://localhost:8000**

---

## Estrutura do projeto

```
ouvidoria/
├── backend/
│   ├── main.py              # Servidor FastAPI principal
│   ├── config.py            # Configurações e credenciais
│   └── routers/
│       ├── manifestacoes.py # Integração API fala.br
│       ├── sei.py           # Integração SEI SOAP v4.0
│       ├── resposta.py      # Geração de resposta com IA (Claude)
│       └── relatorio.py     # Geração de planilhas Excel
├── frontend/
│   └── templates/
│       └── index.html       # Interface principal
├── dados/                   # Planilhas geradas aqui
├── requirements.txt
└── .env.exemplo
```

---

## Templates de resposta

1. Crie uma planilha Excel (.xlsx) com duas colunas:
   - **TipoManifestacao**: ex: Reclamação, Sugestão, Denúncia, Elogio, Solicitação
   - **Template**: o texto padrão de resposta (pode ter campos variáveis)

2. No sistema, acesse **Templates IA** e faça o upload da planilha

A IA (Claude) vai pegar o template do tipo correspondente e personalizar com os dados reais da manifestação.

---

## Configuração no SEI

Para integração com o SEI, siga o documento `SEI-WebServices-v4_0.pdf`:

1. Acesse **Administração → Sistemas** no SEI
2. Cadastre um novo sistema (ex: sigla `OUVIDORIA`)
3. Acesse **Serviços** e cadastre um serviço com autenticação por **Chave de Acesso**
4. Em **Operações**, libere: `Consultar Procedimento`, `Listar Andamentos`, `Lançar Andamento`, `Enviar Processo`
5. Gere a **Chave de Acesso** e salve no `.env`

---

## Fluxo de uso diário

1. Abra http://localhost:8000
2. Vá em **Manifestações** — a fila é sincronizada com o fala.br
3. Clique em **Responder** na manifestação
4. A IA gera o rascunho automaticamente com base no template
5. Revise, edite se necessário, clique **Aprovar e Enviar**
6. O sistema:
   - Publica a resposta no fala.br
   - Registra a tramitação no log interno
7. Para relatórios: vá em **Relatórios** → baixe diário ou mensal em Excel
