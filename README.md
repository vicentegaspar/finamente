# Finamente - Dashboard Financeiro Completo

Aplicação web completa de dashboard de controle financeiro pessoal e corporativo com FastAPI (backend) e SvelteKit 2.0+ (frontend).

## Stack Tecnológica

### Backend
- Python 3.11+
- FastAPI
- PostgreSQL 15+
- SQLAlchemy 2.0+
- Pydantic v2
- JWT (JSON Web Tokens) com bcrypt
- Alembic para migrations

### Frontend
- SvelteKit 2.0+
- TypeScript
- TailwindCSS 3.4+
- Chart.js/Recharts para gráficos
- Axios para HTTP
- Svelte Stores para gerenciamento de estado

## Pré-requisitos

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- npm ou yarn

## Instalação

### Backend

1. Criar ambiente virtual:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. Instalar dependências:
```bash
cd backend
pip install -r requirements.txt
```

3. Configurar variáveis de ambiente:
```bash
cp .env.example .env
# Editar .env com credenciais do banco de dados
```

4. Executar migrations:
```bash
alembic upgrade head
```

5. Executar testes:
```bash
pytest
```

6. Iniciar servidor:
```bash
uvicorn app.main:app --reload
```

### Frontend

1. Instalar dependências:
```bash
cd frontend
npm install
```

2. Configurar variáveis de ambiente:
```bash
cp .env.example .env.local
# Editar .env.local com URL da API
```

3. Executar testes:
```bash
npm test
```

4. Executar em desenvolvimento:
```bash
npm run dev
```

## Estrutura do Projeto

```
.
├── backend/
│   ├── app/
│   │   ├── models/          # Modelos SQLAlchemy
│   │   ├── schemas/          # Schemas Pydantic
│   │   ├── api/v1/          # Rotas da API
│   │   ├── services/         # Lógica de negócio
│   │   ├── utils/           # Utilitários
│   │   └── middleware/      # Middlewares
│   ├── alembic/             # Migrations
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── routes/           # Rotas SvelteKit
│       ├── lib/              # Bibliotecas e utilitários
│       ├── components/       # Componentes reutilizáveis
│       └── features/         # Features por módulo
└── README.md
```

## Funcionalidades

### Módulos Core
- ✅ Autenticação (JWT)
- ✅ Carteiras Financeiras
- ✅ Categorias
- ✅ Transações (Receitas e Despesas)
- ✅ Dashboard com Relatórios

### Módulos Secundários
- ✅ Cartões de Crédito
- Dívidas
- Wishlist
- Investimentos
- Cofrinhos
- Calendário
- Exportação de Relatórios

## Documentação da API

Quando o servidor estiver rodando, acesse:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Licença

Este projeto está sob licença MIT.

