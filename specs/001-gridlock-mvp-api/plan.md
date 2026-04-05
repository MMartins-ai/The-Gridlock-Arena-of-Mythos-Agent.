# Implementation Plan: MVP API The Gridlock

**Branch**: `001-gridlock-mvp-api` | **Date**: 2026-04-05 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-gridlock-mvp-api/spec.md`

## Summary

REST API para o Gridlock Arena of Mythos que gerencia usuários, criaturas e
simulações de batalha em grade 5×5. Construída com FastAPI + Python 3.12,
persiste em MySQL 8 (Docker Compose), protege todos os endpoints com JWT Bearer
e executa simulação turn-based com resolução de batalhas por colisão de criaturas
no grid. Abordagem API-First: schemas Pydantic v2 definidos antes do código;
TDD enforçado em todas as camadas.

## Technical Context

**Language/Version**: Python 3.12  
**Primary Dependencies**: FastAPI (latest), SQLAlchemy 2.x (async), Alembic,
`python-jose[cryptography]`, `passlib[bcrypt]`, `pydantic-settings`, `aiomysql`,
`httpx`, `pytest-asyncio`  
**Storage**: MySQL 8.0 — Docker Compose; SQLite para testes unitários e de integração  
**Testing**: pytest, pytest-asyncio, httpx (async client), pytest-cov  
**Target Platform**: Linux server (Docker container)  
**Project Type**: web-service (REST API)  
**Performance Goals**: < 200ms p95 em todos os endpoints sob carga normal de MVP  
**Constraints**: < 200ms p95; zero secrets hard-coded; grade fixa 5×5; máx. 5 participantes por arena; 3 rounds por simulação  
**Scale/Scope**: MVP — desenvolvedores e testadores internos; sem requisito de alta concorrência nesta fase

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Principle I — TDD**: Estrutura de testes em `tests/unit/`, `tests/integration/` e
  `tests/contract/` planejada; cada tarefa de implementação será precedida por uma tarefa
  de teste correspondente no tasks.md. Red phase enforçado por convenção de PR.
- [x] **Principle II — JWT Security**: Dependency `get_current_user` centralizada em
  `app/dependencies.py` injetada em todos os routers. Rotas públicas são exatamente
  `/auth/login`, `/auth/register` e `/health` — justificativa: ponto de entrada para
  novos usuários e verificação de infra sem autenticação prévia. `JWT_SECRET_KEY` carregado
  exclusivamente via `pydantic-settings` de variável de ambiente.
- [x] **Principle III — Sub-200ms**: `< 200ms p95` capturado em Technical Context.
  Handlers `async def` em todos os routers. Assertions de tempo em todos os grupos de
  testes de integração (`test_*_responds_under_200ms`).
- [x] **Principle IV — API-First**: Schemas Pydantic v2 definidos em `app/schemas/` e
  copiados para `specs/001-gridlock-mvp-api/contracts/` antes de qualquer router ser
  implementado.
- [x] **Principle V — Simplicity**: Estrutura `routers → services → repositories → models`
  reflectida no Project Structure abaixo. Sem camadas adicionais. YAGNI aplicado:
  sem paginação dinâmica de tamanho de grid, sem sistema de convites, sem OAuth.

## Project Structure

### Documentation (this feature)

```text
specs/001-gridlock-mvp-api/
├── plan.md          # Este arquivo
├── research.md      # Phase 0 output
├── data-model.md    # Phase 1 output
├── quickstart.md    # Phase 1 output
├── contracts/       # Phase 1 output — schemas Pydantic v2 por domínio
│   ├── auth.md
│   ├── creatures.md
│   ├── arenas.md
│   └── battle.md
└── tasks.md         # Phase 2 output (/speckit.tasks)
```

### Source Code (repository root)

```text
app/
├── main.py                    # Criação do app FastAPI, registro de routers, middleware
├── config.py                  # pydantic-settings — carrega .env, sem hard-code
├── database.py                # Engine async SQLAlchemy + session factory
├── dependencies.py            # get_current_user (JWT), get_db
├── models/
│   ├── __init__.py
│   ├── user.py                # ORM: users
│   ├── creature.py            # ORM: creatures
│   ├── arena.py               # ORM: arenas
│   ├── arena_participant.py   # ORM: arena_participants
│   └── battle_round.py        # ORM: battle_rounds
├── schemas/
│   ├── __init__.py
│   ├── auth.py                # RegisterRequest, LoginRequest, TokenResponse, UserResponse
│   ├── creature.py            # CreatureCreate, CreatureUpdate, CreatureResponse, CreatureListResponse
│   ├── arena.py               # ArenaCreate, ArenaResponse, ArenaDetailResponse, ParticipantCreate, ParticipantResponse
│   └── battle.py              # RoundResult, SimulateResponse, ScoresResponse, RoundsHistoryResponse
├── routers/
│   ├── __init__.py
│   ├── auth.py                # POST /auth/register, POST /auth/login
│   ├── creatures.py           # GET/POST /creatures, GET/PUT/DELETE /creatures/{id}
│   ├── arenas.py              # GET/POST /arenas, GET/DELETE /arenas/{id},
│   │                          #   POST /arenas/{id}/participants
│   │                          #   POST /arenas/{id}/simulate
│   │                          #   POST /arenas/{id}/next-round
│   │                          #   GET  /arenas/{id}/scores
│   │                          #   GET  /arenas/{id}/rounds
│   └── health.py              # GET /health
├── services/
│   ├── __init__.py
│   ├── auth_service.py        # register, login, create_token, verify_token
│   ├── creature_service.py    # create, list, get, update, delete (com ownership check)
│   ├── arena_service.py       # create, list, get, delete, add_participant
│   └── battle_service.py      # simulate_all, next_round, resolve_battles, move_creatures
└── repositories/
    ├── __init__.py
    ├── user_repository.py
    ├── creature_repository.py
    ├── arena_repository.py
    └── battle_repository.py

tests/
├── conftest.py                # fixtures: async_app, async_db (SQLite), async_client, auth_headers, seeded_arena
├── unit/
│   ├── test_auth_service.py
│   ├── test_creature_service.py
│   ├── test_arena_service.py
│   └── test_battle_service.py
├── integration/
│   ├── test_auth_endpoints.py
│   ├── test_creature_endpoints.py
│   ├── test_arena_endpoints.py
│   └── test_battle_endpoints.py
└── contract/
    ├── test_auth_contract.py
    ├── test_creature_contract.py
    └── test_arena_contract.py

alembic/
├── env.py
└── versions/

docker-compose.yml
Dockerfile
.env.example
requirements.txt
pyproject.toml
```

**Structure Decision**: Web service (API only, sem frontend). Estrutura de único
projeto na raiz do repositório. Camadas explícitas `routers → services → repositories
→ models` dentro de `app/`. Testes em `tests/` com três subdiretórios por tipo
(unit, integration, contract), conforme Princípios I e IV.

## Complexity Tracking

> Nenhuma violação identificada. Todos os princípios constitucionais satisfeitos.
