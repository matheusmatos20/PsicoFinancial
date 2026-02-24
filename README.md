# PsicoFinancial

Sistema web completo para controle financeiro, fluxo de caixa e gestão de atendimentos para psicólogos/terapeutas.

## Stack
- Front-end: HTML + CSS + JavaScript puro (SPA com fetch)
- Back-end: FastAPI + SQLAlchemy + Pydantic
- Auth: JWT access/refresh
- Migrações: Alembic
- Banco: SQLite (dev) ou PostgreSQL (produção)
- Integração Agenda: Google Calendar OAuth 2.0

## Estrutura
```text
PsicoFinancial/
  backend/
    app/
      core/
      models/
      schemas/
      repositories/
      services/
      routers/
      main.py
    alembic/
    tests/
    requirements.txt
    seed.py
  frontend/
    index.html
    assets/css/styles.css
    assets/js/{app,api,components,utils}.js
  uploads/
  .env.example
  README.md
```

## Funcionalidades implementadas
- Login com JWT (`/auth/login`, `/auth/refresh`, `/auth/me`)
- CRUD clientes, sessões, planos, clínicas/contratos
- Financeiro: transações, despesas recorrentes e upload de comprovante
- Relatórios por período + dashboard + export CSV
- Notificações: atrasos, reajuste anual, despesas a vencer
- Regras de reajuste anual em configurações
- Integração Google Agenda:
  - `/google/oauth/start`
  - `/google/oauth/callback`
  - `/google/calendar/sync`
  - `/google/calendar/events`
  - calendário selecionável
- Front-end responsivo com sidebar desktop e menu inferior mobile
- Skeleton loading, estados vazios, toast, modal, máscara monetária
- Tema claro/escuro
- Gráfico simples em canvas na página de atendimentos

## Como rodar local
1. Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
python seed.py
uvicorn app.main:app --reload --port 8000
```

2. Front-end
- Abrir `frontend/index.html` com extensão Live Server (porta 5500), ou qualquer servidor estático.

## Usuário seed
- Email: `demo@psicofinancial.com`
- Senha: `123456`

## Testes
```bash
cd backend
pytest -q
```

## Google Cloud OAuth (Calendar)
1. Acesse Google Cloud Console > APIs & Services.
2. Crie um projeto.
3. Ative `Google Calendar API`.
4. Configure OAuth consent screen.
5. Crie credenciais OAuth 2.0 (Web Application).
6. Authorized redirect URI: `http://localhost:8000/api/v1/google/oauth/callback`
7. Preencha no `.env`:
- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GOOGLE_REDIRECT_URI`

## Segurança e LGPD
- Tokens Google criptografados em repouso (Fernet).
- Logs sem exposição intencional de dados sensíveis.
- Modelo preparado para soft delete (`deleted_at`).
- Exportação CSV de dados financeiros e possibilidade de expansão para política formal de retenção.

## Observações de arquitetura
- Organização por camadas: `routers/ services/ repositories/ models/ schemas/`.
- Timezone padrão `America/Sao_Paulo`.
- Campos monetários no front em `pt-BR`.
- Multi-tenant futuro: todas as entidades já vinculam dados por `user_id`.
