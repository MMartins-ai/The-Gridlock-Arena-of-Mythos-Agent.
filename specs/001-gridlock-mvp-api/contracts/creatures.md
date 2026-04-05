# Contract: Creatures

**Feature**: `001-gridlock-mvp-api`  
**Domain**: Creature CRUD  
**Prefix**: `/creatures`  
**Auth**: JWT obrigatório em todos os endpoints (Princípio II)  
**Implementation**: `app/schemas/creature.py`, `app/routers/creatures.py`

---

## Schemas Pydantic v2

### `CreatureCreate`

```python
class CreatureCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    creature_type: Literal["Dragon", "Goblin", "Ogre", "Troll", "Wizard"]
    power: int = Field(ge=1, le=100)
    health: int = Field(ge=1, le=500)
```

### `CreatureUpdate`

```python
class CreatureUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    power: int | None = Field(default=None, ge=1, le=100)
    health: int | None = Field(default=None, ge=1, le=500)
```

### `CreatureResponse`

```python
class CreatureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    creature_type: str
    power: int
    health: int
    owner_id: int
    created_at: datetime
```

### `CreatureListResponse`

```python
class CreatureListResponse(BaseModel):
    items: list[CreatureResponse]
    total: int
    page: int
    page_size: int
```

---

## Query Parameters — List endpoint

| Param | Tipo | Default | Descrição |
|-------|------|---------|-----------|
| `page` | int ≥ 1 | 1 | Número da página |
| `page_size` | int 1-100 | 20 | Itens por página |
| `creature_type` | str \| None | None | Filtro por tipo |

---

## Endpoint Contracts

### `POST /creatures`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Request body | `CreatureCreate` |
| Response 201 | `CreatureResponse` |
| Response 422 | Pydantic validation errors |

### `GET /creatures`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Query | `page`, `page_size`, `creature_type` |
| Response 200 | `CreatureListResponse` |

### `GET /creatures/{id}`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Path param | `id: int` |
| Response 200 | `CreatureResponse` |
| Response 404 | `{"detail": "Criatura não encontrada"}` |

### `PUT /creatures/{id}`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer (owner only) |
| Path param | `id: int` |
| Request body | `CreatureUpdate` |
| Response 200 | `CreatureResponse` |
| Response 403 | `{"detail": "Acesso proibido"}` |
| Response 404 | `{"detail": "Criatura não encontrada"}` |

### `DELETE /creatures/{id}`

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer (owner only) |
| Path param | `id: int` |
| Response 204 | No content |
| Response 403 | `{"detail": "Acesso proibido"}` |
| Response 404 | `{"detail": "Criatura não encontrada"}` |
