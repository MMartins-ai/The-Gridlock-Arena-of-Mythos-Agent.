# Research: MVP API The Gridlock

**Feature**: `001-gridlock-mvp-api`  
**Phase**: 0 — Pre-implementation research  
**Date**: 2026-04-05

---

## 1. Async FastAPI + SQLAlchemy 2.x + MySQL

### Decision
Usar `asyncio` end-to-end: `AsyncEngine` + `AsyncSession` do SQLAlchemy 2.x com
driver `aiomysql`. Handlers FastAPI declarados como `async def`. Dependency `get_db`
usa `async_sessionmaker` com `expire_on_commit=False`.

### Rationale
FastAPI é ASGI e escala com handlers assíncronos. SQLAlchemy 2.x eliminou a API
legacy `async_scoped_session` em favor de `AsyncSession` diretamente. `aiomysql`
é o driver async de produção para MySQL 8. `expire_on_commit=False` evita
`MissingGreenlet` ao acessar atributos após commit fora de contexto de sessão.

### Alternativas consideradas
- **databases + encode/orm**: menos maduro, ecosystem menor que SQLAlchemy.
- **Tortoise ORM**: API mais simples mas menor compatibilidade com Alembic.
- **SQLAlchemy sync + ThreadPoolExecutor**: evitado — desperdiça workers assíncronos.

### Padrão de sessão

```python
# app/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.config import settings

engine = create_async_engine(settings.database_url, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
```

---

## 2. JWT com python-jose e pydantic-settings (zero hard-code)

### Decision
`python-jose[cryptography]` para geração e validação de tokens HS256.
Todas as configurações (`JWT_SECRET_KEY`, `JWT_ALGORITHM`, `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`,
`DATABASE_URL`) lidas exclusivamente via `pydantic-settings` de variáveis de ambiente.
Nenhuma string de configuração pode aparecer no código-fonte.

### Rationale
`python-jose` é amplamente adotado no ecossistema FastAPI, suporta HS256/RS256 e
integra nativamente com `cryptography`. `pydantic-settings` valida tipos no boot da
aplicação, falhando com erro claro se uma variável obrigatória estiver ausente —
evita que a aplicação suba com configuração silenciosamente incorreta.

### Alternativas consideradas
- **PyJWT**: alternativa válida, porém `python-jose` oferece suporte mais rico a
  algoritmos assimétricos caso o projeto precise migrar para RS256 no futuro.
- **Variáveis em `os.environ` direto**: rejeitado — sem validação de tipos e sem
  valores default documentados.

### Padrão seguro de geração de token

```python
# Gerar secret para produção:
# openssl rand -hex 32

# app/services/auth_service.py
from datetime import datetime, timedelta, timezone
from jose import jwt
from app.config import settings

def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_access_token_expire_minutes
    )
    payload = {"sub": str(user_id), "exp": expire, "iat": datetime.now(timezone.utc)}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
```

---

## 3. Hash de Senhas com passlib bcrypt

### Decision
`passlib[bcrypt]` com `CryptContext(schemes=["bcrypt"], deprecated="auto")`.
Nunca armazenar senha em texto puro. Nunca retornar `hashed_password` em respostas
da API.

### Rationale
bcrypt é o padrão do setor para senhas: salting automático, fator de custo
configurável e resistência a ataques de GPU. `passlib` abstrai a API bcrypt de
forma idiomática e suporta migração de algoritmo.

### Alternativas consideradas
- **argon2**: ligeiramente superior em resistência, mas bcrypt é suficiente para
  MVP e tem suporte mais amplo em ambientes Python.
- **SHA-256 direto**: rejeitado — sem salt automático, vulnerável a rainbow tables.

---

## 4. Estratégia de Testes: SQLite Async para Testes Unitários e de Integração

### Decision
Usar `aiosqlite` como banco de dados em memória para testes de integração e
unitários (via override de `get_db`). Testes de contrato validam apenas
schemas Pydantic, sem DB.

### Rationale
Testes de integração com MySQL real requerem Docker running no CI — adiciona
complexidade de setup. SQLite em memória (`:memory:`) com `aiosqlite` é
instantâneo e compatível com SQLAlchemy 2.x async, cobrindo 95% dos casos.
Divergências de dialeto (JSON nativo, UNSIGNED) são tratadas nos models com
tipos agnósticos (`Text` para JSON nos testes).

### Fixtures padrão

```python
# tests/conftest.py
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest.fixture(scope="function")
async def async_db():
    engine = create_async_engine(TEST_DATABASE_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    async with async_session() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture(scope="function")
async def async_client(async_db):
    from app.main import app
    from app.dependencies import get_db
    app.dependency_overrides[get_db] = lambda: async_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()
```

### Alternativas consideradas
- **pytest-docker + MySQL real**: mais fiel, mas lento no CI e requer privilegios
  de Docker. Reservado para testes de fumaça pré-deploy.
- **Mock do repository inteiro**: usado apenas em testes unitários de service para
  isolar lógica de negócio do banco.

---

## 5. Lógica de Simulação de Batalha (turn-based grid)

### Decision
`BattleService.simulate_all()` e `BattleService.next_round()` operam sobre a
lista de participantes vivos. Movimento simultâneo: todos se movem antes de
resolver batalhas. Resolução de colisão: agrupar por `(row, col)` → identificar
vencedor com `max(power)` → se único, vence e soma poderes dos derrotados; se
empate no máximo, todos eliminados. Borda: `max(0, min(4, pos + delta))`.

### Rationale
O documento de referência (The-Gridlock-Arena-of-Mythos-Agent.md) define exatamente
este comportamento. Movimento simultâneo exige snapshot das posições antes do
processamento — garante que duas criaturas se movendo em direções opostas pelo
mesmo caminho não se "esquivam" mutuamente.

### Algoritmo central

```python
# Pseudocode de next_round
def next_round(participants, round_index, grid_size=5):
    directions = {"UP": (-1,0), "DOWN": (1,0), "LEFT": (0,-1), "RIGHT": (0,1)}
    
    # 1. Mover todos (simultaneamente — snapshot antes de mover)
    for p in alive(participants):
        if round_index < len(p.moves):
            dr, dc = directions[p.moves[round_index]]
            p.current_row = max(0, min(grid_size-1, p.current_row + dr))
            p.current_col = max(0, min(grid_size-1, p.current_col + dc))
    
    # 2. Detectar colisões
    from collections import defaultdict
    cell_map = defaultdict(list)
    for p in alive(participants):
        cell_map[(p.current_row, p.current_col)].append(p)
    
    # 3. Resolver batalhas
    battles = []
    for cell, combatants in cell_map.items():
        if len(combatants) < 2:
            continue
        max_power = max(c.power for c in combatants)
        winners = [c for c in combatants if c.power == max_power]
        losers  = [c for c in combatants if c.power < max_power]
        if len(winners) == 1:
            winners[0].score += sum(l.power for l in losers)
        else:
            losers = combatants  # empate: todos eliminados
        for l in losers:
            l.is_alive = False
        battles.append({"cell": cell, "winners": winners, "losers": losers})
    
    return battles
```

### Alternativas consideradas
- **Resolução sequencial** (primeiro a chegar vence): rejeitada — documento de
  referência especifica movimento simultâneo.
- **Armazenar lógica de batalha no router**: rejeitada — viola Princípio V
  (cada module tem responsabilidade única).

---

## 6. Migrações com Alembic

### Decision
Alembic com `env.py` configurado para detectar models de `app.models` via
`target_metadata = Base.metadata`. Migrations em `alembic/versions/`. Rodar
`alembic upgrade head` no entrypoint do container antes de iniciar Uvicorn.

### Rationale
Alembic é a solução padrão para migrações com SQLAlchemy. Versionamento de schema
é obrigatório para deploys reproduzíveis. Auto-detect via `autogenerate` agiliza
criação de migrations, mas todo script gerado deve ser revisado manualmente antes
de merge.

### Entrypoint sugerido

```dockerfile
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
```

---

## 7. CORS e Middleware

### Decision
Habilitar `CORSMiddleware` com `allow_origins` configurável via variável de
ambiente `CORS_ORIGINS` (padrão: `["*"]` apenas em desenvolvimento).
Adicionar middleware de logging de tempo de resposta para monitorar p95.

### Rationale
MVP sem frontend definido — `allow_origins=["*"]` no desenvolvimento é aceitável.
Em produção, `CORS_ORIGINS` deve listar apenas origens autorizadas. O middleware de
timing registra latência por endpoint, habilitando detecção proativa de degradação.

---

## Resumo de Decisões

| Área | Decisão | Status |
|------|---------|--------|
| Async DB | `AsyncEngine` + `aiomysql` + `aiosqlite` (testes) | ✅ Resolvido |
| Auth | `python-jose` HS256 + `pydantic-settings` | ✅ Resolvido |
| Senhas | `passlib[bcrypt]` | ✅ Resolvido |
| Testes | pytest + `aiosqlite` em memória + httpx AsyncClient | ✅ Resolvido |
| Simulação | Movimento simultâneo + snapshot + colisão por célula | ✅ Resolvido |
| Schema | Alembic revisions + `alembic upgrade head` no boot | ✅ Resolvido |
| CORS | `CORSMiddleware` + `CORS_ORIGINS` env var | ✅ Resolvido |

**Nenhum NEEDS CLARIFICATION remanescente.** Phase 1 pode iniciar.
