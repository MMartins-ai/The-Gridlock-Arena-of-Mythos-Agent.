# Arquitetura — Gridlock Arena of Mythos API

> **Alinhamento com o Constitution v1.0.0**:
> - Princípio I (TDD): testes escritos antes da implementação, red-green-refactor enforçado.
> - Princípio II (JWT): todo endpoint protegido via dependency injection; sem hard-code de secrets.
> - Princípio III (<200ms): handlers assíncronos, queries indexadas, assertions de tempo nos testes.
> - Princípio IV (API-First): schemas Pydantic v2 definidos antes do código.
> - Princípio V (Simplicidade): camadas `routers → services → repositories → models`, YAGNI.

---

## 1. Visão Geral

A **Gridlock Arena of Mythos API** expõe uma interface REST para gerenciar criaturas,
arenas de batalha e simulações de combate no grid 5×5. A API é construída em **FastAPI**
(Python 3.12), persiste dados em **MySQL 8** (Docker Compose), e protege todos os
endpoints com **JWT Bearer tokens**.

```
Cliente HTTP
     │
     ▼
┌─────────────────────────────────────┐
│           FastAPI App               │
│  ┌───────────────────────────────┐  │
│  │  Middleware: CORS, Logging    │  │
│  └───────────────────────────────┘  │
│  ┌──────────────┐ ┌──────────────┐  │
│  │  JWT Auth    │ │  Routers     │  │
│  │  Dependency  │ │  /auth       │  │
│  │  (injetada   │ │  /creatures  │  │
│  │   em todo    │ │  /arenas     │  │
│  │   endpoint)  │ │  /health     │  │
│  └──────────────┘ └──────┬───────┘  │
│                          │          │
│                   ┌──────▼───────┐  │
│                   │   Services   │  │
│                   └──────┬───────┘  │
│                          │          │
│                   ┌──────▼───────┐  │
│                   │ Repositories │  │
│                   └──────┬───────┘  │
└──────────────────────────┼──────────┘
                           │
                    ┌──────▼───────┐
                    │  MySQL 8.0   │
                    │  (Docker)    │
                    └──────────────┘
```

---

## 2. Stack Tecnológica

| Componente          | Tecnologia                                           |
|---------------------|------------------------------------------------------|
| Linguagem           | Python 3.12                                          |
| Framework           | FastAPI (latest stable)                              |
| Banco de Dados      | MySQL 8.0 — Docker Compose                          |
| ORM                 | SQLAlchemy 2.x (async engine) + Alembic (migrations) |
| Autenticação        | JWT via `python-jose[cryptography]` — Bearer scheme  |
| Hash de senhas      | `passlib[bcrypt]`                                    |
| Config de ambiente  | `pydantic-settings` — carrega exclusivamente do `.env`|
| Testes              | `pytest` + `pytest-asyncio` + `httpx` + `pytest-cov` |
| Linting/Formatação  | `ruff` + `black`                                     |
| Containerização     | Docker Compose                                       |

---

## 3. Estrutura do Projeto

```text
gridlock-arena-api/
├── app/
│   ├── main.py                    # Criação do app FastAPI, registro de routers
│   ├── config.py                  # pydantic-settings — lê .env, sem hard-code
│   ├── database.py                # Engine async SQLAlchemy + session factory
│   ├── dependencies.py            # Dependency JWT compartilhada (get_current_user)
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── creature.py
│   │   ├── arena.py
│   │   └── arena_participant.py
│   ├── schemas/                   # Pydantic v2 — contratos de request/response
│   │   ├── auth.py
│   │   ├── creature.py
│   │   ├── arena.py
│   │   └── battle.py
│   ├── routers/                   # Endpoints HTTP
│   │   ├── auth.py
│   │   ├── creatures.py
│   │   ├── arenas.py
│   │   └── health.py
│   ├── services/                  # Regras de negócio
│   │   ├── auth_service.py
│   │   ├── creature_service.py
│   │   ├── arena_service.py
│   │   └── battle_service.py
│   └── repositories/              # Acesso ao banco de dados
│       ├── user_repository.py
│       ├── creature_repository.py
│       ├── arena_repository.py
│       └── battle_repository.py
├── tests/
│   ├── conftest.py                # fixtures: app, db, client autenticado
│   ├── unit/                      # TDD: services e repositories isolados (mocks)
│   │   ├── test_auth_service.py
│   │   ├── test_creature_service.py
│   │   ├── test_arena_service.py
│   │   └── test_battle_service.py
│   ├── integration/               # TDD: endpoints end-to-end com DB em memória
│   │   ├── test_auth_endpoints.py
│   │   ├── test_creature_endpoints.py
│   │   ├── test_arena_endpoints.py
│   │   └── test_battle_endpoints.py
│   └── contract/                  # Validação de schemas Pydantic e status codes
│       ├── test_auth_contract.py
│       ├── test_creature_contract.py
│       └── test_arena_contract.py
├── alembic/
│   ├── env.py
│   └── versions/
├── docker-compose.yml
├── Dockerfile
├── .env.example                   # Commitado; .env consta no .gitignore
├── requirements.txt
└── pyproject.toml
```

---

## 4. Configuração Docker

### `docker-compose.yml`

```yaml
version: "3.9"

services:
  db:
    image: mysql:8.0
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: ${MYSQL_DATABASE}
      MYSQL_USER: ${MYSQL_USER}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD}
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build: .
    restart: always
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      db:
        condition: service_healthy

volumes:
  mysql_data:
```

### `Dockerfile`

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### `.env.example` (commitado no repositório — `.env` está no `.gitignore`)

```dotenv
# Banco de dados
MYSQL_ROOT_PASSWORD=changeme
MYSQL_DATABASE=gridlock_db
MYSQL_USER=gridlock_user
MYSQL_PASSWORD=changeme
DATABASE_URL=mysql+aiomysql://gridlock_user:changeme@db:3306/gridlock_db

# JWT — gerado com: openssl rand -hex 32
JWT_SECRET_KEY=replace_with_a_random_256bit_value
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> **Regra de ouro**: nenhuma secret é declarada no código-fonte.
> `config.py` usa `pydantic-settings` para carregar variáveis de ambiente.
> Qualquer arquivo `.env` DEVE estar listado no `.gitignore`.

---

## 5. Schema do Banco de Dados

```sql
-- Usuários (autenticação)
CREATE TABLE users (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    email       VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    is_active   BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_email (email),
    INDEX idx_users_username (username)
);

-- Criaturas (templates reutilizáveis)
CREATE TABLE creatures (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    start_row   TINYINT UNSIGNED NOT NULL,
    start_col   TINYINT UNSIGNED NOT NULL,
    power       TINYINT UNSIGNED NOT NULL,
    icon        VARCHAR(10)  NOT NULL,
    owner_id    INT UNSIGNED NOT NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_creatures_owner (owner_id)
);

-- Arenas (sessões de batalha)
CREATE TABLE arenas (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    grid_size   TINYINT UNSIGNED NOT NULL DEFAULT 5,
    status      ENUM('pending','running','finished') NOT NULL DEFAULT 'pending',
    owner_id    INT UNSIGNED NOT NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_arenas_owner (owner_id),
    INDEX idx_arenas_status (status)
);

-- Participantes de cada arena (creature + moves atribuídos)
CREATE TABLE arena_participants (
    id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    arena_id     INT UNSIGNED NOT NULL,
    creature_id  INT UNSIGNED NOT NULL,
    moves        JSON         NOT NULL,   -- ex: ["RIGHT","DOWN","RIGHT"]
    current_row  TINYINT UNSIGNED NOT NULL,
    current_col  TINYINT UNSIGNED NOT NULL,
    score        SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    is_alive     BOOLEAN      NOT NULL DEFAULT TRUE,
    FOREIGN KEY (arena_id)    REFERENCES arenas(id)   ON DELETE CASCADE,
    FOREIGN KEY (creature_id) REFERENCES creatures(id) ON DELETE CASCADE,
    UNIQUE INDEX uq_participant (arena_id, creature_id),
    INDEX idx_participants_arena (arena_id)
);

-- Histórico de rounds
CREATE TABLE battle_rounds (
    id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    arena_id     INT UNSIGNED NOT NULL,
    round_number TINYINT UNSIGNED NOT NULL,
    events       JSON NOT NULL,           -- batalhas, movimentos do round
    board_state  JSON NOT NULL,           -- snapshot do grid após o round
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (arena_id) REFERENCES arenas(id) ON DELETE CASCADE,
    INDEX idx_rounds_arena (arena_id)
);
```

---

## 6. Camada de Segurança — JWT

### Fluxo de autenticação

```
1. POST /auth/login  →  valida credentials  →  retorna access_token (JWT)
2. Cliente inclui: Authorization: Bearer <token>
3. FastAPI dependency `get_current_user` valida token em toda requisição protegida
4. Token expirado/inválido → HTTP 401 Unauthorized (imediato, sem consulta ao DB)
```

### Implementação da dependency (sem hard-code)

```python
# app/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    jwt_secret_key: str          # lido de JWT_SECRET_KEY no .env
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60
    database_url: str

    class Config:
        env_file = ".env"

settings = Settings()
```

```python
# app/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from app.config import settings

bearer_scheme = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        user_id: int = int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = await user_repository.get_by_id(db, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário não encontrado")
    return user
```

Todos os routers protegidos recebem `current_user: User = Depends(get_current_user)`.
Os únicos endpoints **públicos** são `/auth/login`, `/auth/register` e `/health`.

---

## 7. Endpoints da API

### Convenções

- Base URL: `http://localhost:8000`
- Todas as respostas em JSON
- Erros: `{ "detail": "<mensagem>" }`
- Autenticação: `Authorization: Bearer <jwt_token>` em todos os endpoints exceto os públicos
- Tempo de resposta alvo: **< 200ms p95**

---

### 7.1 Autenticação (públicos)

#### `POST /auth/register`

Registra um novo usuário.

**Request**
```http
POST /auth/register
Content-Type: application/json

{
  "username": "aragorn",
  "email": "aragorn@mythos.io",
  "password": "Str0ng!Pass#2026"
}
```

**Response `201 Created`**
```json
{
  "id": 1,
  "username": "aragorn",
  "email": "aragorn@mythos.io",
  "is_active": true,
  "created_at": "2026-04-05T10:00:00Z"
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `422 Unprocessable Entity` | Campos ausentes ou tipo inválido |
| `409 Conflict` | Username ou e-mail já cadastrado |

---

#### `POST /auth/login`

Retorna um JWT access token.

**Request**
```http
POST /auth/login
Content-Type: application/json

{
  "email": "aragorn@mythos.io",
  "password": "Str0ng!Pass#2026"
}
```

**Response `200 OK`**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `401 Unauthorized` | Credenciais inválidas |
| `422 Unprocessable Entity` | Campos ausentes |

---

### 7.2 Health Check (público)

#### `GET /health`

**Response `200 OK`**
```json
{
  "status": "ok",
  "database": "connected",
  "version": "1.0.0"
}
```

---

### 7.3 Criaturas (protegidos — JWT obrigatório)

#### `GET /creatures`

Lista as criaturas do usuário autenticado (paginado).

**Request**
```http
GET /creatures?page=1&size=10
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "items": [
    {
      "id": 1,
      "name": "Dragon",
      "start_row": 0,
      "start_col": 0,
      "power": 7,
      "icon": "🐉",
      "owner_id": 1,
      "created_at": "2026-04-05T10:05:00Z"
    },
    {
      "id": 2,
      "name": "Goblin",
      "start_row": 0,
      "start_col": 2,
      "power": 3,
      "icon": "👺",
      "owner_id": 1,
      "created_at": "2026-04-05T10:06:00Z"
    }
  ],
  "total": 5,
  "page": 1,
  "size": 10
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `401 Unauthorized` | Token ausente ou expirado |

---

#### `POST /creatures`

Cria uma nova criatura.

**Request**
```http
POST /creatures
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Wizard",
  "start_row": 4,
  "start_col": 1,
  "power": 6,
  "icon": "🧙"
}
```

**Response `201 Created`**
```json
{
  "id": 3,
  "name": "Wizard",
  "start_row": 4,
  "start_col": 1,
  "power": 6,
  "icon": "🧙",
  "owner_id": 1,
  "created_at": "2026-04-05T10:07:00Z"
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `401 Unauthorized` | Token ausente ou expirado |
| `422 Unprocessable Entity` | `power` ≤ 0, `start_row`/`start_col` fora do grid |

---

#### `GET /creatures/{creature_id}`

Retorna uma criatura pelo ID.

**Request**
```http
GET /creatures/3
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "id": 3,
  "name": "Wizard",
  "start_row": 4,
  "start_col": 1,
  "power": 6,
  "icon": "🧙",
  "owner_id": 1,
  "created_at": "2026-04-05T10:07:00Z"
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `401 Unauthorized` | Token ausente ou expirado |
| `403 Forbidden` | Criatura pertence a outro usuário |
| `404 Not Found` | Criatura não existe |

---

#### `PUT /creatures/{creature_id}`

Atualiza uma criatura existente.

**Request**
```http
PUT /creatures/3
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Archmage",
  "start_row": 4,
  "start_col": 1,
  "power": 8,
  "icon": "🧙"
}
```

**Response `200 OK`**
```json
{
  "id": 3,
  "name": "Archmage",
  "start_row": 4,
  "start_col": 1,
  "power": 8,
  "icon": "🧙",
  "owner_id": 1,
  "created_at": "2026-04-05T10:07:00Z"
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `401 Unauthorized` | Token ausente ou expirado |
| `403 Forbidden` | Criatura pertence a outro usuário |
| `404 Not Found` | Criatura não existe |
| `422 Unprocessable Entity` | Dados inválidos |

---

#### `DELETE /creatures/{creature_id}`

Remove uma criatura.

**Request**
```http
DELETE /creatures/3
Authorization: Bearer <token>
```

**Response `204 No Content`**

**Erros**

| Status | Condição |
|--------|----------|
| `401 Unauthorized` | Token ausente ou expirado |
| `403 Forbidden` | Criatura pertence a outro usuário |
| `404 Not Found` | Criatura não existe |

---

### 7.4 Arenas (protegidos — JWT obrigatório)

#### `POST /arenas`

Cria uma nova arena de batalha.

**Request**
```http
POST /arenas
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Torneio das Sombras"
}
```

**Response `201 Created`**
```json
{
  "id": 1,
  "name": "Torneio das Sombras",
  "grid_size": 5,
  "status": "pending",
  "owner_id": 1,
  "created_at": "2026-04-05T10:10:00Z",
  "participants": []
}
```

---

#### `GET /arenas`

Lista arenas do usuário autenticado.

**Request**
```http
GET /arenas?page=1&size=10
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "items": [
    {
      "id": 1,
      "name": "Torneio das Sombras",
      "grid_size": 5,
      "status": "finished",
      "owner_id": 1,
      "created_at": "2026-04-05T10:10:00Z"
    }
  ],
  "total": 1,
  "page": 1,
  "size": 10
}
```

---

#### `GET /arenas/{arena_id}`

Retorna detalhes completos da arena, incluindo estado atual do grid.

**Request**
```http
GET /arenas/1
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "id": 1,
  "name": "Torneio das Sombras",
  "grid_size": 5,
  "status": "running",
  "owner_id": 1,
  "created_at": "2026-04-05T10:10:00Z",
  "participants": [
    {
      "id": 1,
      "creature_id": 1,
      "creature_name": "Dragon",
      "creature_icon": "🐉",
      "current_row": 0,
      "current_col": 1,
      "score": 3,
      "is_alive": true,
      "moves": ["RIGHT", "DOWN", "RIGHT"]
    },
    {
      "id": 2,
      "creature_id": 2,
      "creature_name": "Goblin",
      "creature_icon": "👺",
      "current_row": 0,
      "current_col": 1,
      "score": 0,
      "is_alive": false,
      "moves": ["LEFT", "DOWN", "LEFT"]
    }
  ],
  "board": [
    ["🤺","⬜️","⬜️","⬜️","⬜️"],
    ["👹","⬜️","⬜️","👿","⬜️"],
    ["⬜️","⬜️","⬜️","⬜️","⬜️"],
    ["⬜️","🧙","⬜️","⬜️","⬜️"],
    ["⬜️","⬜️","⬜️","⬜️","⬜️"]
  ]
}
```

---

#### `DELETE /arenas/{arena_id}`

Remove uma arena e todos os dados associados.

**Request**
```http
DELETE /arenas/1
Authorization: Bearer <token>
```

**Response `204 No Content`**

---

### 7.5 Participantes da Arena (protegidos — JWT obrigatório)

#### `POST /arenas/{arena_id}/participants`

Adiciona uma criatura à arena com a sequência de movimentos.
Apenas permitido enquanto `status == "pending"`.

**Request**
```http
POST /arenas/1/participants
Authorization: Bearer <token>
Content-Type: application/json

{
  "creature_id": 1,
  "moves": ["RIGHT", "DOWN", "RIGHT"]
}
```

**Response `201 Created`**
```json
{
  "id": 1,
  "arena_id": 1,
  "creature_id": 1,
  "creature_name": "Dragon",
  "creature_icon": "🐉",
  "moves": ["RIGHT", "DOWN", "RIGHT"],
  "current_row": 0,
  "current_col": 0,
  "score": 0,
  "is_alive": true
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `400 Bad Request` | Arena não está em status `pending` |
| `404 Not Found` | Arena ou criatura não existe |
| `409 Conflict` | Criatura já adicionada à arena |
| `422 Unprocessable Entity` | Movimentos inválidos (aceitos: UP, DOWN, LEFT, RIGHT) |

---

### 7.6 Simulação de Batalha (protegidos — JWT obrigatório)

#### `POST /arenas/{arena_id}/simulate`

Executa a simulação completa (todos os rounds de uma vez).

**Request**
```http
POST /arenas/1/simulate
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "arena_id": 1,
  "status": "finished",
  "rounds": [
    {
      "round_number": 1,
      "movements": [
        { "creature": "Dragon",  "icon": "🐉", "from": [0,0], "to": [0,1] },
        { "creature": "Goblin",  "icon": "👺", "from": [0,2], "to": [0,1] },
        { "creature": "Ogre",    "icon": "👹", "from": [2,0], "to": [1,0] },
        { "creature": "Troll",   "icon": "👿", "from": [2,2], "to": [1,2] },
        { "creature": "Wizard",  "icon": "🧙", "from": [4,1], "to": [3,1] }
      ],
      "battles": [
        {
          "cell": [0,1],
          "winner": { "creature": "Dragon", "icon": "🐉", "power": 7, "points_earned": 3 },
          "defeated": [
            { "creature": "Goblin", "icon": "👺", "power": 3 }
          ]
        }
      ],
      "board": [
        ["⬜️","🤺","⬜️","⬜️","⬜️"],
        ["👹","⬜️","👿","⬜️","⬜️"],
        ["⬜️","⬜️","⬜️","⬜️","⬜️"],
        ["⬜️","🧙","⬜️","⬜️","⬜️"],
        ["⬜️","⬜️","⬜️","⬜️","⬜️"]
      ]
    },
    {
      "round_number": 2,
      "movements": [
        { "creature": "Dragon", "icon": "🐉", "from": [0,1], "to": [1,1] },
        { "creature": "Ogre",   "icon": "👹", "from": [1,0], "to": [1,1] },
        { "creature": "Troll",  "icon": "👿", "from": [1,2], "to": [1,1] },
        { "creature": "Wizard", "icon": "🧙", "from": [3,1], "to": [2,1] }
      ],
      "battles": [
        {
          "cell": [1,1],
          "winner": { "creature": "Dragon", "icon": "🐉", "power": 7, "points_earned": 9 },
          "defeated": [
            { "creature": "Ogre",  "icon": "👹", "power": 5 },
            { "creature": "Troll", "icon": "👿", "power": 4 }
          ]
        }
      ],
      "board": [
        ["⬜️","⬜️","⬜️","⬜️","⬜️"],
        ["⬜️","🤺","⬜️","⬜️","⬜️"],
        ["⬜️","🧙","⬜️","⬜️","⬜️"],
        ["⬜️","⬜️","⬜️","⬜️","⬜️"],
        ["⬜️","⬜️","⬜️","⬜️","⬜️"]
      ]
    },
    {
      "round_number": 3,
      "movements": [
        { "creature": "Dragon", "icon": "🐉", "from": [1,1], "to": [1,2] },
        { "creature": "Wizard", "icon": "🧙", "from": [2,1], "to": [2,0] }
      ],
      "battles": [],
      "board": [
        ["⬜️","⬜️","⬜️","⬜️","⬜️"],
        ["⬜️","⬜️","🐉","⬜️","⬜️"],
        ["🧙","⬜️","⬜️","⬜️","⬜️"],
        ["⬜️","⬜️","⬜️","⬜️","⬜️"],
        ["⬜️","⬜️","⬜️","⬜️","⬜️"]
      ]
    }
  ],
  "final_scores": [
    { "creature": "Dragon", "icon": "🐉", "score": 12 },
    { "creature": "Goblin", "icon": "👺", "score": 0 },
    { "creature": "Ogre",   "icon": "👹", "score": 0 },
    { "creature": "Troll",  "icon": "👿", "score": 0 },
    { "creature": "Wizard", "icon": "🧙", "score": 0 }
  ]
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `400 Bad Request` | Arena já foi simulada (`status == "finished"`) ou sem participantes |
| `404 Not Found` | Arena não existe |

---

#### `POST /arenas/{arena_id}/next-round`

Avança exatamente um round (útil para depuração passo a passo).

**Request**
```http
POST /arenas/1/next-round
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "arena_id": 1,
  "round_number": 1,
  "movements": [
    { "creature": "Dragon",  "icon": "🐉", "from": [0,0], "to": [0,1] },
    { "creature": "Goblin",  "icon": "👺", "from": [0,2], "to": [0,1] }
  ],
  "battles": [
    {
      "cell": [0,1],
      "winner": { "creature": "Dragon", "icon": "🐉", "power": 7, "points_earned": 3 },
      "defeated": [
        { "creature": "Goblin", "icon": "👺", "power": 3 }
      ]
    }
  ],
  "board": [
    ["⬜️","🤺","⬜️","⬜️","⬜️"],
    ["👹","⬜️","👿","⬜️","⬜️"],
    ["⬜️","⬜️","⬜️","⬜️","⬜️"],
    ["⬜️","🧙","⬜️","⬜️","⬜️"],
    ["⬜️","⬜️","⬜️","⬜️","⬜️"]
  ],
  "arena_status": "running"
}
```

**Erros**

| Status | Condição |
|--------|----------|
| `400 Bad Request` | Arena já finalizada ou não iniciada |
| `404 Not Found` | Arena não existe |

---

#### `GET /arenas/{arena_id}/scores`

Retorna o placar atual da arena.

**Request**
```http
GET /arenas/1/scores
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "arena_id": 1,
  "arena_name": "Torneio das Sombras",
  "status": "finished",
  "scores": [
    { "rank": 1, "creature": "Dragon", "icon": "🐉", "score": 12, "is_alive": true },
    { "rank": 2, "creature": "Wizard", "icon": "🧙", "score": 0,  "is_alive": true },
    { "rank": 3, "creature": "Ogre",   "icon": "👹", "score": 0,  "is_alive": false },
    { "rank": 3, "creature": "Troll",  "icon": "👿", "score": 0,  "is_alive": false },
    { "rank": 3, "creature": "Goblin", "icon": "👺", "score": 0,  "is_alive": false }
  ]
}
```

---

#### `GET /arenas/{arena_id}/rounds`

Retorna o histórico de todos os rounds da arena.

**Request**
```http
GET /arenas/1/rounds
Authorization: Bearer <token>
```

**Response `200 OK`**
```json
{
  "arena_id": 1,
  "total_rounds": 3,
  "rounds": [
    {
      "round_number": 1,
      "events_summary": "Dragon derrotou Goblin em [0,1]",
      "created_at": "2026-04-05T10:15:00Z"
    },
    {
      "round_number": 2,
      "events_summary": "Dragon derrotou Ogre e Troll em [1,1]",
      "created_at": "2026-04-05T10:15:01Z"
    },
    {
      "round_number": 3,
      "events_summary": "Sem batalhas",
      "created_at": "2026-04-05T10:15:02Z"
    }
  ]
}
```

---

## 8. Estratégia TDD

### Ciclo obrigatório por endpoint

```
1. RED   — Escrever o teste de integração e o teste unitário do service.
           Confirmar que FALHAM antes de qualquer implementação.
2. GREEN — Implementar o mínimo de código para os testes passarem.
3. REFACTOR — Melhorar o código sem alterar comportamento.
              Todos os testes DEVEM permanecer verdes.
```

### Estrutura dos testes

#### Testes unitários (`tests/unit/`)

Testam services e repositories isoladamente com mocks de DB.

```python
# tests/unit/test_battle_service.py

import pytest
from unittest.mock import AsyncMock
from app.services.battle_service import BattleService

@pytest.mark.asyncio
async def test_creatures_with_same_power_are_both_eliminated():
    """RED: escrever antes de implementar o battle_service"""
    repo = AsyncMock()
    service = BattleService(arena_repository=repo)

    participants = [
        {"name": "Dragon",  "power": 7, "row": 1, "col": 1, "is_alive": True},
        {"name": "Goblin",  "power": 7, "row": 1, "col": 1, "is_alive": True},
    ]
    result = await service.resolve_battles(participants)

    assert result["Dragon"]["is_alive"] is False
    assert result["Goblin"]["is_alive"] is False

@pytest.mark.asyncio
async def test_winner_earns_sum_of_defeated_powers():
    """RED: Dragon(7) vs Goblin(3) → Dragon ganha 3 pontos"""
    repo = AsyncMock()
    service = BattleService(arena_repository=repo)

    participants = [
        {"name": "Dragon", "power": 7, "row": 0, "col": 1, "is_alive": True},
        {"name": "Goblin", "power": 3, "row": 0, "col": 1, "is_alive": True},
    ]
    result = await service.resolve_battles(participants)

    assert result["Dragon"]["is_alive"] is True
    assert result["Dragon"]["score_delta"] == 3
    assert result["Goblin"]["is_alive"] is False
```

#### Testes de integração (`tests/integration/`)

Testam endpoints end-to-end com banco de dados em memória (SQLite async) ou
MySQL de teste via Docker. Incluem **assertions de tempo**.

```python
# tests/integration/test_arena_endpoints.py

import time
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_arena_returns_201_and_pending_status(
    async_client: AsyncClient, auth_headers: dict
):
    """RED: endpoint POST /arenas deve retornar 201 e status pending"""
    response = await async_client.post(
        "/arenas",
        json={"name": "Arena de Teste"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "pending"
    assert data["grid_size"] == 5

@pytest.mark.asyncio
async def test_create_arena_responds_under_200ms(
    async_client: AsyncClient, auth_headers: dict
):
    """Princípio III: tempo de resposta < 200ms"""
    start = time.perf_counter()
    await async_client.post(
        "/arenas",
        json={"name": "Perf Test Arena"},
        headers=auth_headers,
    )
    elapsed_ms = (time.perf_counter() - start) * 1000
    assert elapsed_ms < 200, f"Resposta levou {elapsed_ms:.1f}ms — excedeu 200ms"

@pytest.mark.asyncio
async def test_endpoint_requires_jwt_authentication(async_client: AsyncClient):
    """Princípio II: endpoint sem token deve retornar 401"""
    response = await async_client.post("/arenas", json={"name": "Test"})
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_simulate_full_arena_returns_correct_dragon_score(
    async_client: AsyncClient, auth_headers: dict, seeded_arena_id: int
):
    """RED: simulação completa deve retornar Dragon com 12 pontos"""
    response = await async_client.post(
        f"/arenas/{seeded_arena_id}/simulate",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    scores = {s["creature"]: s["score"] for s in data["final_scores"]}
    assert scores["Dragon"] == 12
```

#### Testes de contrato (`tests/contract/`)

Validam que os schemas Pydantic cobrem todos os campos obrigatórios da resposta.

```python
# tests/contract/test_arena_contract.py

import pytest
from app.schemas.arena import ArenaCreateResponse, ArenaDetailResponse

def test_arena_create_response_schema_has_required_fields():
    """Princípio IV (API-First): contrato da response deve incluir campos mínimos"""
    fields = ArenaCreateResponse.model_fields
    for field in ("id", "name", "grid_size", "status", "owner_id", "created_at"):
        assert field in fields, f"Campo obrigatório '{field}' ausente no schema"

def test_arena_status_only_accepts_valid_enum_values():
    data = {"id": 1, "name": "Test", "grid_size": 5,
            "status": "invalid_status", "owner_id": 1, "created_at": "2026-04-05T00:00:00Z"}
    with pytest.raises(Exception):
        ArenaCreateResponse(**data)
```

---

## 9. Mapeamento Completo de Endpoints

| Método | Rota | Autenticação | Status Sucesso | Descrição |
|--------|------|-------------|----------------|-----------|
| `POST` | `/auth/register` | ❌ Público | `201` | Registra usuário |
| `POST` | `/auth/login` | ❌ Público | `200` | Retorna JWT |
| `GET` | `/health` | ❌ Público | `200` | Health check |
| `GET` | `/creatures` | ✅ JWT | `200` | Lista criaturas (paginado) |
| `POST` | `/creatures` | ✅ JWT | `201` | Cria criatura |
| `GET` | `/creatures/{id}` | ✅ JWT | `200` | Busca criatura por ID |
| `PUT` | `/creatures/{id}` | ✅ JWT | `200` | Atualiza criatura |
| `DELETE` | `/creatures/{id}` | ✅ JWT | `204` | Remove criatura |
| `GET` | `/arenas` | ✅ JWT | `200` | Lista arenas (paginado) |
| `POST` | `/arenas` | ✅ JWT | `201` | Cria arena |
| `GET` | `/arenas/{id}` | ✅ JWT | `200` | Detalhes da arena + board |
| `DELETE` | `/arenas/{id}` | ✅ JWT | `204` | Remove arena |
| `POST` | `/arenas/{id}/participants` | ✅ JWT | `201` | Adiciona criatura à arena |
| `POST` | `/arenas/{id}/simulate` | ✅ JWT | `200` | Simula batalha completa |
| `POST` | `/arenas/{id}/next-round` | ✅ JWT | `200` | Avança um round |
| `GET` | `/arenas/{id}/scores` | ✅ JWT | `200` | Placar atual |
| `GET` | `/arenas/{id}/rounds` | ✅ JWT | `200` | Histórico de rounds |

---

## 10. Constitution Check — Verificação Obrigatória

| Princípio | Gate | Status |
|-----------|------|--------|
| **I — TDD** | Testes `unit/`, `integration/` e `contract/` escritos antes da implementação; Red phase confirmado | ✅ Previsto |
| **II — JWT** | Dependency `get_current_user` injetada em todos os routers; apenas `/auth/*` e `/health` são públicos; `JWT_SECRET_KEY` carregado exclusivamente do `.env` | ✅ Previsto |
| **III — <200ms** | Handlers `async def`; queries com índices; `test_*_responds_under_200ms` em todos os grupos de integração | ✅ Previsto |
| **IV — API-First** | Schemas Pydantic v2 em `app/schemas/` definidos antes dos routers; `/docs` OpenAPI live | ✅ Previsto |
| **V — Simplicidade** | Estrutura `routers → services → repositories → models`; imports somente descendentes; YAGNI | ✅ Previsto |

---

## 11. Segurança — Checklist

- [ ] Nenhum secret hard-coded no código-fonte (bloqueante via CI)
- [ ] `.env` listado no `.gitignore`
- [ ] `.env.example` commitado sem valores reais
- [ ] `JWT_SECRET_KEY` gerado com `openssl rand -hex 32`
- [ ] Senhas armazenadas como hash bcrypt via `passlib`
- [ ] Tokens com `exp` configurável via `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`
- [ ] Rotas públicas restritas a `/auth/login`, `/auth/register`, `/health`
- [ ] Retorno imediato de `401` para tokens expirados/inválidos (sem consulta ao DB)
- [ ] HTTPS obrigatório em produção (terminação no proxy reverso/load balancer)
- [ ] Validação de ownership nos endpoints de criatura e arena (`403 Forbidden`)
