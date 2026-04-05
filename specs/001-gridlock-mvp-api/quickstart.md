# Quickstart — The Gridlock Arena of Mythos API

**Feature**: `001-gridlock-mvp-api`  
**Branch**: `001-gridlock-mvp-api`

---

## Pré-requisitos

| Ferramenta | Versão mínima |
|------------|---------------|
| Python | 3.12 |
| Docker + Docker Compose | 24+ |
| make (opcional) | qualquer |

---

## 1. Clonar e configurar o ambiente

```bash
git clone <repo-url>
cd The-Gridlock-Arena-of-Mythos-Agent.
git checkout 001-gridlock-mvp-api

# Criar o virtualenv
python3.12 -m venv .venv
source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

---

## 2. Variáveis de ambiente

```bash
cp .env.example .env
```

Edite `.env` com valores reais (nunca commitar o arquivo `.env`):

```dotenv
DATABASE_URL=mysql+aiomysql://gridlock:gridlock@localhost:3306/gridlock_db
JWT_SECRET_KEY=<gere com: openssl rand -hex 32>
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60
CORS_ORIGINS=http://localhost:3000
```

> **Gerar secret key:**
> ```bash
> openssl rand -hex 32
> ```

---

## 3. Subir o banco de dados (Docker)

```bash
docker compose up -d db
# Aguardar o MySQL estar pronto (~10 s)
docker compose ps
```

---

## 4. Executar as migrations

```bash
alembic upgrade head
```

---

## 5. Iniciar a API

```bash
uvicorn app.main:app --reload --port 8000
```

Acesse a documentação interativa: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 6. Executar os testes

```bash
# Todos os testes (sem Docker — usa SQLite in-memory)
pytest

# Com cobertura
pytest --cov=app --cov-report=term-missing

# Apenas testes unitários
pytest tests/unit/

# Apenas testes de integração
pytest tests/integration/
```

> Cobertura mínima: **80%** (gate do pipeline CI/CD).

---

## 7. Exemplo completo de uso (cURL)

### 7.1 Registrar usuário

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "player1", "email": "player1@example.com", "password": "s3cr3tP@ss"}'
```

### 7.2 Fazer login e obter token

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "player1@example.com", "password": "s3cr3tP@ss"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
```

### 7.3 Criar criaturas

```bash
curl -X POST http://localhost:8000/creatures \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Ignis", "creature_type": "Dragon", "power": 90, "health": 300}'

curl -X POST http://localhost:8000/creatures \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Grix", "creature_type": "Goblin", "power": 40, "health": 100}'
```

### 7.4 Criar arena e adicionar participantes

```bash
# Criar arena
ARENA_ID=$(curl -s -X POST http://localhost:8000/arenas \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Arena Alpha"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")

# Adicionar Ignis na posição (0,0)
curl -X POST http://localhost:8000/arenas/$ARENA_ID/participants \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"creature_id": 1, "initial_x": 0, "initial_y": 0}'

# Adicionar Grix na posição (4,4)
curl -X POST http://localhost:8000/arenas/$ARENA_ID/participants \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"creature_id": 2, "initial_x": 4, "initial_y": 4}'
```

### 7.5 Simular batalha completa

```bash
curl -X POST http://localhost:8000/arenas/$ARENA_ID/simulate \
  -H "Authorization: Bearer $TOKEN"
```

### 7.6 Ver placar

```bash
curl http://localhost:8000/arenas/$ARENA_ID/scores \
  -H "Authorization: Bearer $TOKEN"
```

---

## 8. Estrutura de pastas

```
app/
  main.py             # FastAPI app factory
  config.py           # pydantic-settings (lê .env)
  dependencies.py     # get_db, get_current_user
  models/             # SQLAlchemy ORM models
  schemas/            # Pydantic v2 schemas
  routers/            # FastAPI routers (auth, creatures, arenas, battle)
  services/           # Business logic
  repositories/       # DB access layer
tests/
  conftest.py         # fixtures compartilhadas (TestClient + SQLite async)
  unit/               # testes de serviços e repositórios (sem I/O)
  integration/        # testes de endpoints via httpx AsyncClient
  contract/           # validação de schemas Pydantic
alembic/              # migrations
  versions/
.env.example          # template de variáveis de ambiente
docker-compose.yml    # MySQL 8 + adminer
```
