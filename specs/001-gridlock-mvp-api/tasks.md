# Tasks: MVP API The Gridlock

**Feature**: `001-gridlock-mvp-api`  
**Branch**: `001-gridlock-mvp-api`  
**Date**: 2026-04-05  
**Input**: [plan.md](plan.md) · [spec.md](spec.md) · [data-model.md](data-model.md) · [contracts/](contracts/)  
**Total tasks**: 75 | **Total user stories**: 4

> **Constitution Principle I — TDD MANDATORY**: Tests MUST be written and confirmed
> **failing (Red phase)** before any implementation task in Phases 3–6 begins.
> All test tasks carry ⚠️ prefix. Green phase = make the test pass. Refactor = clean without breaking.

---

## Format

```
- [ ] T### [P] [USn] Description — file/path.py
```

- **[P]**: Parallelizable — different files, no incomplete dependencies
- **[USn]**: User story label (Phase 3+ only)
- **File paths** are relative to repository root

---

## Phase 1: Setup

**Purpose**: Project skeleton, dependency manifest, Docker and tooling configuration.

- [x] T001 Create top-level directory structure: `app/`, `app/models/`, `app/schemas/`, `app/routers/`, `app/services/`, `app/repositories/`, `tests/`, `tests/unit/`, `tests/integration/`, `tests/contract/`, `alembic/`
- [x] T002 Create `pyproject.toml` with all runtime and dev dependencies: `fastapi`, `uvicorn[standard]`, `sqlalchemy[asyncio]`, `aiomysql`, `alembic`, `python-jose[cryptography]`, `passlib[bcrypt]`, `pydantic[email]`, `pydantic-settings`; dev: `pytest`, `pytest-asyncio`, `pytest-cov`, `httpx`, `aiosqlite`, `ruff`
- [x] T003 [P] Create `docker-compose.yml` with MySQL 8.0 service (`gridlock_db`, port 3306) and optional Adminer service — `docker-compose.yml`
- [x] T004 [P] Create `.env.example` with all required variables: `DATABASE_URL`, `TEST_DATABASE_URL`, `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `JWT_EXPIRE_MINUTES`, `CORS_ORIGINS` — no real values, only placeholder comments — `.env.example`
- [x] T005 [P] Create `Dockerfile` (Python 3.12-slim, `pip install`, `alembic upgrade head && uvicorn`) — `Dockerfile`
- [x] T006 [P] Create `.gitignore` including `.env`, `__pycache__/`, `.venv/`, `*.pyc`, `htmlcov/`, `.coverage`
- [x] T007 [P] Configure `ruff` and `pytest` in `pyproject.toml`: ruff rules `E,W,F,I,S`, pytest `asyncio_mode = "auto"`, `testpaths = ["tests"]`, coverage min 80% — `pyproject.toml`

**Checkpoint**: Repository skeleton exists. `docker compose up -d db` starts MySQL.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared infrastructure that MUST be complete before any user story can begin.

> ⚠️ **CRITICAL**: No Phase 3–6 work can begin until this phase is complete.

- [x] T008 Create `app/config.py` — `pydantic-settings` `Settings` class reading all env vars from `.env`; fail fast at startup if any required var is absent — `app/config.py`
- [x] T009 Create `app/database.py` — `create_async_engine`, `async_sessionmaker(expire_on_commit=False)`, `Base = DeclarativeBase()` — `app/database.py`
- [x] T010 [P] Create `app/models/__init__.py` exporting all ORM models — `app/models/__init__.py`
- [x] T011 [P] Create ORM model `User` (`id`, `username`, `email`, `hashed_password`, `is_active`, `created_at`; unique indexes on email+username) — `app/models/user.py`
- [x] T012 [P] Create ORM model `Creature` (`id`, `name`, `creature_type`, `power`, `health`, `owner_id` FK→users, `created_at`; index on `owner_id`) — `app/models/creature.py`
- [x] T013 [P] Create ORM model `Arena` (`id`, `name`, `status` ENUM pending/in_progress/finished, `owner_id` FK→users, `created_at`; indexes on `owner_id`, `status`) — `app/models/arena.py`
- [x] T014 [P] Create ORM model `ArenaParticipant` (`id`, `arena_id` FK→arenas, `creature_id` FK→creatures, `current_x`, `current_y`, `score`, `is_alive`; UNIQUE(`arena_id`, `creature_id`)) — `app/models/arena_participant.py`
- [x] T015 [P] Create ORM model `BattleRound` (`id`, `arena_id` FK→arenas CASCADE DELETE, `round_number`, `events` JSON, `board_state` JSON, `created_at`; index on `arena_id`) — `app/models/battle_round.py`
- [x] T016 Configure `alembic/env.py` for async SQLAlchemy: import `Base` from `app/database.py`, read `DATABASE_URL` from env, use `run_async_migrations()` pattern — `alembic/env.py`
- [x] T017 Generate initial Alembic migration creating all 5 tables (`users`, `creatures`, `arenas`, `arena_participants`, `battle_rounds`) with correct FK constraints and indexes — `alembic/versions/0001_initial_schema.py`
- [x] T018 Create `tests/conftest.py` with shared async fixtures: `async_engine` (SQLite `aiosqlite`), `async_db` (AsyncSession), `async_client` (httpx AsyncClient with `get_db` override), `registered_user` fixture (create user + return auth headers), `seeded_arena` fixture (arena with 2 participants) — `tests/conftest.py`
- [x] T019 Create `app/dependencies.py` with `get_db` dependency (yielding `AsyncSession`) and stub `get_current_user` (raises `NotImplementedError` until US1 implementation) — `app/dependencies.py`
- [x] T020 Create `app/routers/health.py` — `GET /health` returning `{"status": "ok", "db": "connected"}` after async DB ping; no auth — `app/routers/health.py`
- [x] T021 Create `app/main.py` — FastAPI app factory, `CORSMiddleware` with `CORS_ORIGINS` from settings, register health router, configure exception handlers for `HTTPException` and `RequestValidationError` — `app/main.py`

**Checkpoint**: `uvicorn app.main:app` starts. `GET /health` returns 200. All models importable.

---

## Phase 3: User Story 1 — Acesso e Autenticação de Usuários (P1) 🎯 MVP

**Goal**: Users can register, login and receive a JWT token; protected endpoints reject invalid tokens.

**Independent Test**: Call `POST /auth/register` + `POST /auth/login` and verify the returned token allows access to `GET /health` with `Authorization: Bearer <token>`.

### ⚠️ Tests — US1 (TDD Red Phase — write FIRST, confirm FAILING)

- [x] T022 [P] [US1] Contract test — instantiate `RegisterRequest`, `LoginRequest`, `TokenResponse`, `UserResponse` with valid and invalid payloads; assert Pydantic validation errors on missing/wrong fields — `tests/contract/test_auth_contract.py`
- [x] T023 [P] [US1] Unit test — `AuthService.register()`: creates user with hashed password, raises `ConflictError` on duplicate email/username; mock `UserRepository` — `tests/unit/test_auth_service.py`
- [x] T024 [P] [US1] Unit test — `AuthService.login()`: returns `TokenResponse` on valid creds, raises `UnauthorizedError` on wrong password or inactive user — `tests/unit/test_auth_service.py`
- [x] T025 [P] [US1] Integration test — `POST /auth/register` 201+body, duplicate returns 409, invalid payload returns 422 — `tests/integration/test_auth_endpoints.py`
- [x] T026 [P] [US1] Integration test — `POST /auth/login` 200+token, wrong password 401; protected endpoint with valid token 200, invalid token 401, missing token 401 — `tests/integration/test_auth_endpoints.py`

### Implementation — US1

- [x] T027 [P] [US1] Create Pydantic v2 schemas: `RegisterRequest`, `LoginRequest`, `TokenResponse`, `UserResponse` (per contracts/auth.md) — `app/schemas/auth.py`
- [x] T028 [P] [US1] Create `UserRepository`: `get_by_email()`, `get_by_username()`, `create()`, `get_by_id()` — `app/repositories/user_repository.py`
- [x] T029 [US1] Create `AuthService`: `register()` (hash pw with passlib bcrypt, check duplicate, persist), `login()` (verify pw, return token), `create_access_token()` (python-jose HS256, exp from settings), `verify_token()` — `app/services/auth_service.py`
- [x] T030 [US1] Implement `get_current_user` dependency in `app/dependencies.py`: extract Bearer token from `Authorization` header, decode JWT, load user from DB, raise 401 if invalid/expired/inactive — `app/dependencies.py`
- [x] T031 [US1] Create `app/routers/auth.py`: `POST /auth/register` (201, no auth), `POST /auth/login` (200, no auth) using `AuthService`; no `hashed_password` in any response — `app/routers/auth.py`
- [x] T032 [US1] Register auth router in `app/main.py` with prefix `/auth` — `app/main.py`

**Checkpoint**: `POST /auth/register` + `POST /auth/login` work. JWT token grants access to protected routes. All US1 tests green.

---

## Phase 4: User Story 2 — Gerenciamento do Catálogo de Criaturas (P2)

**Goal**: Authenticated users can create, list, get, update and delete their own creatures; cross-user access returns 403.

**Independent Test**: With an authenticated user, create a creature, list creatures (paginated), get by ID, update power, delete — all returning correct data. Create a second user and confirm they cannot access the first user's creatures.

### ⚠️ Tests — US2 (TDD Red Phase — write FIRST, confirm FAILING)

- [x] T033 [P] [US2] Contract test — validate `CreatureCreate`, `CreatureUpdate`, `CreatureResponse`, `CreatureListResponse` schemas; assert `creature_type` must be one of the 5 valid values, `power` in [1,100] — `tests/contract/test_creature_contract.py`
- [x] T034 [P] [US2] Unit test — `CreatureService.create()`, `list_by_owner()` (pagination), `get()` (404 if not found, 403 if wrong owner), `update()` (403 if wrong owner), `delete()` (403 if wrong owner) — `tests/unit/test_creature_service.py`
- [x] T035 [P] [US2] Integration test — `POST /creatures` 201, `GET /creatures` 200+pagination, `GET /creatures/{id}` 200 — `tests/integration/test_creature_endpoints.py`
- [x] T036 [P] [US2] Integration test — `PUT /creatures/{id}` 200, `DELETE /creatures/{id}` 204; ownership checks: other user gets 403 on GET/PUT/DELETE — `tests/integration/test_creature_endpoints.py`
- [x] T037 [P] [US2] Integration test — `GET /creatures` and `GET /creatures/{id}` respond in < 200ms (timing assertion) — `tests/integration/test_creature_endpoints.py`

### Implementation — US2

- [x] T038 [P] [US2] Create Pydantic v2 schemas: `CreatureCreate`, `CreatureUpdate`, `CreatureResponse`, `CreatureListResponse` (per contracts/creatures.md) — `app/schemas/creature.py`
- [x] T039 [P] [US2] Create `CreatureRepository`: `create()`, `get_by_id()`, `list_by_owner()` (with optional type filter and LIMIT/OFFSET), `update()`, `delete()` — `app/repositories/creature_repository.py`
- [x] T040 [US2] Create `CreatureService`: business logic layer wrapping repository; enforce ownership (403 `HTTPException`) on `get`, `update`, `delete`; compute pagination metadata — `app/services/creature_service.py`
- [x] T041 [US2] Create `app/routers/creatures.py`: `POST /creatures` (201), `GET /creatures` (200+pagination), `GET /creatures/{id}` (200), `PUT /creatures/{id}` (200), `DELETE /creatures/{id}` (204); all routes use `Depends(get_current_user)` — `app/routers/creatures.py`
- [x] T042 [US2] Register creatures router in `app/main.py` with prefix `/creatures` — `app/main.py`

**Checkpoint**: Full creature CRUD works. Ownership enforcement returns 403. Pagination works. US2 tests green.

---

## Phase 5: User Story 3 — Criação e Configuração de Arenas (P3)

**Goal**: Authenticated users can create arenas, add creatures as participants with initial positions, list arenas, and view the 5×5 grid state.

**Independent Test**: Create arena, add 2 participants on distinct cells, call `GET /arenas/{id}` — verify `grid` reflects both creatures at their initial positions. Verify adding participant to non-pending arena returns 409.

### ⚠️ Tests — US3 (TDD Red Phase — write FIRST, confirm FAILING)

- [x] T043 [P] [US3] Contract test — validate `ArenaCreate`, `ArenaResponse`, `ArenaDetailResponse`, `ParticipantCreate`, `ParticipantResponse`; assert grid is `list[list[str]]` of shape 5×5 — `tests/contract/test_arena_contract.py`
- [x] T044 [P] [US3] Unit test — `ArenaService.create()`, `add_participant()` (duplicate creature 400, non-pending arena 409, position occupied 400), `build_grid()` (5×5 matrix correct placement) — `tests/unit/test_arena_service.py`
- [x] T045 [P] [US3] Integration test — `POST /arenas` 201, `GET /arenas` 200+pagination, `GET /arenas/{id}` 200 with grid — `tests/integration/test_arena_endpoints.py`
- [x] T046 [P] [US3] Integration test — `POST /arenas/{id}/participants` 201; duplicate creature 400; arena not pending 409; position occupied 400 — `tests/integration/test_arena_endpoints.py`
- [x] T047 [P] [US3] Integration test — arena ownership: other user trying to add participant gets 403; `GET /arenas/{id}` for another user's arena returns 403; `GET /arenas` returns only owned arenas — `tests/integration/test_arena_endpoints.py`

### Implementation — US3

- [x] T048 [P] [US3] Create Pydantic v2 schemas: `ArenaCreate`, `ArenaResponse`, `ArenaDetailResponse`, `ParticipantCreate`, `ParticipantResponse` (per contracts/arenas.md) — `app/schemas/arena.py`
- [x] T049 [P] [US3] Create `ArenaRepository`: `create()`, `get_by_id()` (eager-load participants+creature), `list_by_owner()`, `add_participant()`, `update_status()` — `app/repositories/arena_repository.py`
- [x] T050 [US3] Create `ArenaService`: `create_arena()`, `add_participant()` (validate position bounds, duplicate, status gate, ownership), `build_grid()` (iterate active participants → 5×5 list-of-lists with creature name or `""`) — `app/services/arena_service.py`
- [x] T051 [US3] Create `app/routers/arenas.py`: `POST /arenas` (201), `GET /arenas` (200), `GET /arenas/{id}` (200 with grid), `POST /arenas/{id}/participants` (201); all routes use `Depends(get_current_user)` — `app/routers/arenas.py`
- [x] T052 [US3] Register arenas router in `app/main.py` with prefix `/arenas` — `app/main.py`

**Checkpoint**: Arena CRUD + participant management works. Grid reflects real positions. US3 tests green.

---

## Phase 6: User Story 4 — Simulação de Batalha e Resultados (P4)

**Goal**: Authenticated arena owner can run full simulation or advance round-by-round; battle resolution, scoring and immutable round history are persisted; canonical scenario Dragon ends with 12 pts.

**Independent Test**: Seed canonical arena (Dragon/7, Goblin/3, Ogre/5, Troll/4, Wizard/6 at distinct positions), call `POST /arenas/{id}/simulate`, assert `winner == "Dragon"` and Dragon `battles_won` score equals 12 in scores response.

### ⚠️ Tests — US4 (TDD Red Phase — write FIRST, confirm FAILING)

- [x] T053 [P] [US4] Unit test — `BattleService.move_creatures()`: creatures move to adjacent cell; boundary clamping (creature at 0,0 moving UP/LEFT stays at 0,0); all moves use position snapshot before mutation — `tests/unit/test_battle_service.py`
- [x] T054 [P] [US4] Unit test — `BattleService.resolve_battles()`: single occupant → no battle; two creatures different power → stronger wins, loser eliminated, winner gains loser's power as score; two creatures same power → both eliminated, no score — `tests/unit/test_battle_service.py`
- [x] T055 [P] [US4] Unit test — deterministic canonical scenario: Dragon(power=7) collides with all others across 3 rounds → `dragon.score == 12`, all others `is_alive == False` — `tests/unit/test_battle_service.py`
- [x] T056 [P] [US4] Integration test — `POST /arenas/{id}/simulate` 200: returns `SimulateResponse` with `total_rounds`, `winner`, `rounds` list, `final_grid`; arena status becomes `finished` — `tests/integration/test_battle_endpoints.py`
- [x] T057 [P] [US4] Integration test — `POST /arenas/{id}/simulate/next-round` 200 step-by-step: each call advances one round; `finished=true` on last round; subsequent call on finished arena returns 409 — `tests/integration/test_battle_endpoints.py`
- [x] T058 [P] [US4] Integration test — `GET /arenas/{id}/scores` 200: returns `ScoresResponse` with all participants ranked; `GET /arenas/{id}/rounds` 200: full round history with movements and battles — `tests/integration/test_battle_endpoints.py`
- [x] T059 [P] [US4] Integration test — simulate with < 2 participants returns 400; already-finished arena returns 409; non-owner gets 403 on simulate endpoints — `tests/integration/test_battle_endpoints.py`
- [x] T060 [P] [US4] Integration test — `POST /arenas/{id}/simulate` responds in < 200ms for a 5-participant arena (timing assertion) — `tests/integration/test_battle_endpoints.py`

### Implementation — US4

- [x] T061 [P] [US4] Create Pydantic v2 schemas: `MovementEvent`, `BattleEvent`, `RoundResult`, `SimulateResponse`, `NextRoundResponse`, `ScoreEntry`, `ScoresResponse`, `RoundsHistoryResponse` (per contracts/battle.md) — `app/schemas/battle.py`
- [x] T062 [P] [US4] Create `BattleRepository`: `create_round()` (persist immutable `BattleRound`), `list_rounds_by_arena()` (ordered by `round_number`), `get_participants_by_arena()`, `update_participant()` (position, score, is_alive) — `app/repositories/battle_repository.py`
- [x] T063 [US4] Implement `BattleService.move_creatures()`: take position snapshot of all active participants, compute new position for each (clamp to [0,4]), return list of `MovementEvent`, update participant positions in memory (not yet DB) — `app/services/battle_service.py`
- [x] T064 [US4] Implement `BattleService.resolve_battles()`: group participants by destination cell after movement; for each contested cell find max power, eliminate losers (`is_alive=False`), add sum of defeated powers to winner's score; tie → all eliminated; return list of `BattleEvent` — `app/services/battle_service.py`
- [x] T065 [US4] Implement `BattleService.simulate_round()` (orchestrate T063+T064, persist `BattleRound`, update DB participants, check arena termination ≤ 1 alive → `status=finished`) and `simulate_all()` (loop until finished, return `SimulateResponse`) and `next_round()` (single round, return `NextRoundResponse`) — `app/services/battle_service.py`
- [x] T066 [US4] Create `app/routers/battle.py`: `POST /arenas/{id}/simulate`, `POST /arenas/{id}/simulate/next-round`, `GET /arenas/{id}/scores`, `GET /arenas/{id}/rounds`; all routes use `Depends(get_current_user)` — `app/routers/battle.py`
- [x] T067 [US4] Register battle router in `app/main.py` (routes nested under `/arenas`) — `app/main.py`

**Checkpoint**: Full simulation works. Canonical scenario produces correct result. All US4 tests green.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Coverage gate, error handling consistency, security validation, final integration.

- [x] T068 [P] Add global exception handlers in `app/main.py` for `RequestValidationError` (422 consistent body) and unhandled `Exception` (500 with no stacktrace leak) — `app/main.py`
- [x] T069 [P] Add structured request logging middleware in `app/main.py` (log method, path, status code, duration_ms; no token values or passwords logged) — `app/main.py`
- [x] T070 [P] Add `GET /auth/me` endpoint returning current `UserResponse` via `Depends(get_current_user)` — `app/routers/auth.py`
- [x] T071 [P] Create `tests/integration/test_security.py`: verify every non-public endpoint returns 401 with missing `Authorization` header; verify no endpoint ever returns `hashed_password` field; verify `POST /auth/register` with SQL-injection-like username `"'; DROP TABLE users;--"` returns 422 (Pydantic pattern rejects it) — `tests/integration/test_security.py`
- [x] T072 [P] Create `tests/integration/test_performance.py`: loop through all 15 protected endpoints with warm DB and assert each responds in < 200ms — `tests/integration/test_performance.py`
- [x] T073 [P] Add `ruff` secret-pattern rule and `grep -rn "SECRET\|PASSWORD\|TOKEN" app/` to `Makefile` pre-commit target to catch any hard-coded credentials at CI time — `Makefile`
- [ ] T074 Run full test suite; confirm `pytest --cov=app --cov-fail-under=80` passes; fix any coverage gaps — all test files
- [ ] T075 Verify `alembic upgrade head` applies cleanly from a fresh DB; run `docker compose up -d db && alembic upgrade head && uvicorn app.main:app` end-to-end smoke test — `alembic/versions/`

**Checkpoint**: Coverage ≥ 80%. No secrets hard-coded. All 15 endpoints respond < 200ms. Pipeline ready.

---

## Dependency Graph

```
Phase 1 (Setup)
    └─► Phase 2 (Foundational)
            ├─► Phase 3 (US1 Auth) ──────────────────────────────────────────┐
            │       └─► Phase 4 (US2 Creatures) ──────────────────────────┐  │
            │               └─► Phase 5 (US3 Arenas) ─────────────────┐  │  │
            │                       └─► Phase 6 (US4 Battle) ───────┐  │  │  │
            └────────────────────────────────────────────────────────┴──┴──┴──┴─► Final Phase
```

**Key**: Each phase depends on all previous phases. Within a phase, `[P]`-marked tasks can run in parallel.

---

## Parallel Execution Per Phase

### Phase 3 (US1 Auth) — can run in parallel after T021:
```
T022 (contract test)  ──┐
T023 (unit register)  ──┤
T024 (unit login)     ──┤  → all confirm RED → T027 (schemas) ──┬──► T029 (service)
T025 (integ register) ──┤                      T028 (repo)   ──┘        └──► T030 (deps)
T026 (integ login)    ──┘                                                         └──► T031 (router) ──► T032
```

### Phase 4 (US2 Creatures) — can run in parallel after T032:
```
T033 (contract)  ──┐
T034 (unit)      ──┤  → RED confirmed → T038 (schemas) ──┬──► T040 (service) ──► T041 (router) ──► T042
T035 (integ 1)   ──┤                    T039 (repo)    ──┘
T036 (integ 2)   ──┤
T037 (integ perf)──┘
```

### Phase 5 (US3 Arenas) — can run in parallel after T042:
```
T043 (contract) ──┐
T044 (unit)     ──┤  → RED confirmed → T048 (schemas) ──┬──► T050 (service) ──► T051 (router) ──► T052
T045 (integ 1)  ──┤                    T049 (repo)    ──┘
T046 (integ 2)  ──┤
T047 (integ 3)  ──┘
```

### Phase 6 (US4 Battle) — can run in parallel after T052:
```
T053 (unit move)   ──┐
T054 (unit battle) ──┤  → RED confirmed → T061 (schemas) ──┬──► T063 (move_creatures)  ──┐
T055 (unit canon.) ──┤                    T062 (repo)    ──┘    T064 (resolve_battles) ──┤
T056 (integ sim.)  ──┤                                           T065 (orchestration)   ──┘
T057 (integ next)  ──┤                                                                      └─► T066 (router) ──► T067
T058 (integ scores)──┤
T059 (integ guard) ──┤
T060 (integ perf.) ──┘
```

---

## Implementation Strategy

### MVP Scope (Suggested — minimum viable demo)

Complete **Phase 1 + Phase 2 + Phase 3 (US1)** first. This delivers:
- ✅ Working FastAPI with Docker MySQL
- ✅ JWT authentication (register + login)
- ✅ Protected endpoints
- ✅ Health check

Then **Phase 4 (US2)** to unlock creature management before battle simulation.

### Incremental Delivery

| Release | Stories | Value Delivered |
|---------|---------|-----------------|
| v0.1 | US1 | Working auth API; can run full test suite |
| v0.2 | US1 + US2 | Creature catalog; ownership enforced |
| v0.3 | US1 + US2 + US3 | Arena configuration; grid visualization |
| v1.0 | US1–US4 + Polish | Full battle simulation; canonical test passes |

---

## Task Summary

| Phase | Tasks | Tests | Impl | Story |
|-------|-------|-------|------|-------|
| Phase 1: Setup | T001–T007 | 0 | 7 | — |
| Phase 2: Foundational | T008–T021 | 1 (conftest) | 14 | — |
| Phase 3: US1 Auth | T022–T032 | 5 | 6 | US1 (P1) |
| Phase 4: US2 Creatures | T033–T042 | 5 | 5 | US2 (P2) |
| Phase 5: US3 Arenas | T043–T052 | 5 | 5 | US3 (P3) |
| Phase 6: US4 Battle | T053–T067 | 8 | 7 | US4 (P4) |
| Final: Polish | T068–T075 | 3 | 5 | — |
| **Total** | **75** | **27** | **49** | |

### Parallel Opportunities Identified

- **Phase 1**: T003–T007 all parallel after T002
- **Phase 2**: T010–T015 (all 5 ORM models) parallel after T009
- **Phase 3–6**: All red-phase test tasks are parallel with each other within the phase
- **Phase 3–6**: Schema and repository tasks are parallel with each other
- **Final Phase**: T068–T073 all parallel after T067

### Independent Test Criteria Per Story

| Story | Verification Command |
|-------|---------------------|
| US1 | `pytest tests/unit/test_auth_service.py tests/integration/test_auth_endpoints.py` |
| US2 | `pytest tests/unit/test_creature_service.py tests/integration/test_creature_endpoints.py` |
| US3 | `pytest tests/unit/test_arena_service.py tests/integration/test_arena_endpoints.py` |
| US4 | `pytest tests/unit/test_battle_service.py tests/integration/test_battle_endpoints.py` |
| All | `pytest --cov=app --cov-fail-under=80` |
