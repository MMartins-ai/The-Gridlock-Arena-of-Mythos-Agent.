# Contract: Arenas

**Feature**: `001-gridlock-mvp-api`  
**Domain**: Arena Management  
**Prefix**: `/arenas`  
**Auth**: JWT obrigatório em todos os endpoints (Princípio II)  
**Implementation**: `app/schemas/arena.py`, `app/routers/arenas.py`

---

## Schemas Pydantic v2

### `ArenaCreate`

```python
class ArenaCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
```

### `ParticipantCreate`

```python
class ParticipantCreate(BaseModel):
    creature_id: int
    initial_x: int = Field(ge=0, le=4)
    initial_y: int = Field(ge=0, le=4)
```

### `ParticipantResponse`

```python
class ParticipantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    creature_id: int
    creature_name: str
    creature_type: str
    power: int
    health: int
    pos_x: int
    pos_y: int
    is_eliminated: bool
```

### `ArenaResponse`

```python
class ArenaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    owner_id: int
    status: Literal["pending", "in_progress", "finished"]
    created_at: datetime
```

### `ArenaDetailResponse`

```python
class ArenaDetailResponse(ArenaResponse):
    participants: list[ParticipantResponse]
    grid: list[list[str]]  # 5×5; célula = creature_name ou "" (vazio)
```

---

## Grid Layout

- Dimensão: 5 × 5 (índice 0–4 em ambos os eixos)
- `grid[y][x]` → nome da criatura na posição (x, y), ou `""` se vazia
- Criaturas eliminadas não aparecem no grid

---

## Endpoint Contracts

### `POST /arenas`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Request body | `ArenaCreate` |
| Response 201 | `ArenaResponse` |
| Response 422 | Pydantic validation errors |

### `GET /arenas`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Query | `page: int = 1`, `page_size: int = 20` |
| Response 200 | `{"items": list[ArenaResponse], "total": int, "page": int, "page_size": int}` |

### `GET /arenas/{id}`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Path param | `id: int` |
| Response 200 | `ArenaDetailResponse` |
| Response 404 | `{"detail": "Arena não encontrada"}` |

### `POST /arenas/{id}/participants`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer (arena owner only) |
| Path param | `id: int` |
| Request body | `ParticipantCreate` |
| Response 201 | `ParticipantResponse` |
| Response 400 | `{"detail": "Posição já ocupada"}` ou `{"detail": "Criatura já adicionada"}` |
| Response 403 | `{"detail": "Acesso proibido"}` |
| Response 404 | `{"detail": "Arena ou criatura não encontrada"}` |
| Response 409 | `{"detail": "Arena já finalizada — não é possível adicionar participantes"}` |
