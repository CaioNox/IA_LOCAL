# Ouvidoria ANTAQ — Sistema Unificado v2.0

Sistema completo de gestão de manifestações da **Agência Nacional de Transportes Aquaviários (ANTAQ)**, com dashboard, Kanban, integração com fala.br e SEI, e IA (Gemini · OpenAI · Claude).

---

## Arquitetura

```
ouvidoria-antaq/
├── backend/                  # FastAPI (Python 3.12)
│   ├── main.py               # App principal + CORS + routers
│   ├── config.py             # Configurações e variáveis de ambiente
│   ├── models/
│   │   └── schemas.py        # Pydantic models (Manifestacao, Status, etc.)
│   ├── services/
│   │   └── ia_service.py     # Serviço IA multi-provider (Gemini/OpenAI/Claude)
│   ├── routers/
│   │   ├── manifestacoes.py  # CRUD + integração fala.br
│   │   ├── kanban.py         # Gestão de status (drag & drop)
│   │   ├── dashboard.py      # KPIs, tendências, SLA
│   │   ├── resposta_ia.py    # Classificação, resumo, rascunho
│   │   ├── relatorio.py      # Exportação Excel (.xlsx)
│   │   ├── sei.py            # Integração SEI (SOAP v4.0)
│   │   └── normativos.py     # Busca de normas ANTAQ
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # React 18 + Vite
│   ├── src/
│   │   ├── App.jsx           # Roteamento (React Router v6)
│   │   ├── services/
│   │   │   └── api.js        # Camada de acesso à API
│   │   ├── components/
│   │   │   ├── layout/       # Sidebar + Topbar
│   │   │   └── ui/           # Badge, Card, Btn, StatCard, Filtros
│   │   └── pages/
│   │       ├── Dashboard.jsx # KPIs + gráficos (Recharts)
│   │       ├── Manifestacoes.jsx # Lista com filtros e paginação
│   │       ├── Kanban.jsx    # Board drag & drop (@dnd-kit)
│   │       ├── Detalhe.jsx   # Detalhe + IA + envio de resposta
│   │       ├── Relatorios.jsx # Exportação diária/mensal
│   │       └── Configuracoes.jsx # Status e variáveis
│   ├── package.json
│   └── Dockerfile
├── dados/                    # JSON persistidos localmente
│   ├── kanban_estado.json
│   └── registro_tramitacoes.json
├── docker-compose.yml
└── .env.exemplo
```

---

## Decisões Técnicas

| Decisão | Escolha | Justificativa |
|---|---|---|
| Framework frontend | **React 18 + Vite** | Ecossistema maduro, hot reload rápido, ampla oferta de libs |
| Drag & drop | **@dnd-kit** | Acessível, performático, sem dependência de jQuery |
| Gráficos | **Recharts** | Declarativo, responsivo, integra naturalmente com React |
| Estilo | **CSS Modules** | Scoped sem runtime overhead, sem conflitos |
| IA principal | **Gemini 1.5 Pro** | Melhor custo-benefício, contexto grande, API REST simples |
| IA backup | **OpenAI GPT-4o-mini** | Fallback confiável |
| Backend | **FastAPI** | Mantido do sistema original; assíncrono, tipado, autodoc |
| Persistência estado Kanban | **JSON local** | Sem depender de banco externo; portável |
| Relatórios | **openpyxl** | Excel nativo sem Office instalado |

---

## Como Rodar

### Pré-requisitos
- Python 3.12+
- Node.js 20+
- (Opcional) Docker + Docker Compose

### 1. Configurar variáveis de ambiente

```bash
cd ouvidoria-antaq
cp .env.exemplo .env
# Edite o .env com suas credenciais
```

### 2. Rodar o backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Documentação Swagger disponível em: http://localhost:8000/api/docs

### 3. Rodar o frontend

```bash
cd frontend
npm install
npm run dev
```

Acesse: http://localhost:5173

### 4. (Alternativa) Docker Compose

```bash
docker-compose up --build
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000/api/docs

---

## Funcionalidades

### Dashboard
- 8 KPIs em tempo real: total, pendentes, respondidas, vencidas, em alerta, recebidas hoje, tempo médio, taxa de resposta
- Gráfico de tendência dos últimos 30 dias (AreaChart)
- Distribuição por tipo de manifestação (PieChart)
- Distribuição por status Kanban (BarChart)
- Painel de SLA com percentual dentro do prazo

### Lista de Manifestações
- Paginação e filtros avançados (tipo, prioridade, status, período, busca textual)
- Indicação visual de prazos: vencido (vermelho), em alerta (amarelo), normal
- Exportação Excel diária e mensal

### Kanban
- 6 colunas: Recebida → Em Análise → Em Resposta → Aguardando → Respondida → Encerrada
- Drag & drop com atualização otimista no front e persistência via API
- Cards com indicação de prioridade e alertas de prazo

### Detalhe da Manifestação + IA
- Metadados completos: protocolo, órgão, datas, prazo, SEI
- Geração de **rascunho de resposta** com IA (Gemini/OpenAI/Claude)
- **Classificação automática**: tipo, prioridade, categoria, resumo, palavras-chave, sentimento
- Envio direto da resposta ao fala.br + atualização do Kanban
- Histórico de tramitações

### IA — Fallback automático
1. Tenta **Gemini** (se `GEMINI_API_KEY` configurado)
2. Fallback para **OpenAI** (se `OPENAI_API_KEY` configurado)
3. Fallback para **Claude** (se `ANTHROPIC_API_KEY` configurado)

---

## Melhorias Futuras

1. **Autenticação** — SSO com Gov.br (OAuth2) para controle de acesso por perfil
2. **Banco de dados** — PostgreSQL + pgvector para busca semântica de manifestações similares
3. **Notificações** — Alertas por e-mail/WhatsApp quando prazo estiver próximo
4. **Busca semântica** — Encontrar manifestações similares usando embeddings
5. **App mobile** — PWA ou React Native para equipe em campo
6. **BI integrado** — Power BI / Metabase conectado via API para relatórios gerenciais avançados
7. **Auditoria** — Log completo de todas as ações do usuário com timestamp
8. **Multi-órgão** — Suporte a múltiplos órgãos/unidades com perfis de acesso separados
9. **Chatbot** — Interface de chat para cidadão consultar status via fala.br
10. **Ingestão de normativos** — Indexação automática de resoluções ANTAQ para embasar respostas da IA

---

## Integrações

| Sistema | Protocolo | Endpoint |
|---|---|---|
| fala.br | REST/JSON | `https://falabr.cgu.gov.br/api/` |
| SEI ANTAQ | SOAP v4.0 | WSDL configurável via env |
| Gemini | REST/JSON | `generativelanguage.googleapis.com` |
| OpenAI | REST/JSON | `api.openai.com` |
| Anthropic | SDK Python | `api.anthropic.com` |
