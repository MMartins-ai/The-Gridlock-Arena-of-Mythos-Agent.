# Contract: Battle

**Feature**: `001-gridlock-mvp-api`  
**Domain**: Battle Simulation  
**Prefix**: `/arenas/{id}/simulate`  
**Auth**: JWT obrigatório em todos os endpoints (Princípio II)  
**Implementation**: `app/schemas/battle.py`, `app/routers/battle.py`, `app/services/battle_service.py`

---

## Schemas Pydantic v2

### `MovementEvent`

```python
class MovementEvent(BaseModel):
    creature_id: int
    creature_name: str
    from_x: int
    from_y: int
    to_x: int
    to_y: int
```

### `BattleEvent`

```python
class BattleEvent(BaseModel):
    cell_x: int
    cell_y: int
    combatants: list[str]     # nomes das criaturas que colidiram
    winner: str | None        # None = todos eliminados (empate)
    eliminated: list[str]
```

### `RoundResult`

```python
class RoundResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    round_number: int
    movements: list[MovementEvent]
    battles: list[BattleEvent]
    survivors: list[str]      # nomes das criaturas ainda ativas
```

### `SimulateResponse`

```python
class SimulateResponse(BaseModel):
    arena_id: int
    total_rounds: int
    winner: str | None        # None = nenhum sobrevivente
    rounds: list[RoundResult]
    final_grid: list[list[str]]  # 5×5
```

### `NextRoundResponse`

```python
class NextRoundResponse(BaseModel):
    arena_id: int
    round: RoundResult
    finished: bool
    winner: str | None
    current_grid: list[list[str]]
```

### `ScoresResponse`

```python
class ScoreEntry(BaseModel):
    creature_name: str
    creature_type: str
    rounds_survived: int
    battles_won: int
    final_position: int | None  # 1 = campeão, None = sem classificação

class ScoresResponse(BaseModel):
    arena_id: int
    entries: list[ScoreEntry]
```

### `RoundsHistoryResponse`

```python
class RoundsHistoryResponse(BaseModel):
    arena_id: int
    total_rounds: int
    rounds: list[RoundResult]
```

---

## Algoritmo de Simulação (referência)

1. Snapshot das posições atuais de todas as criaturas ativas.
2. Cada criatura move-se para uma célula adjacente aleatória (incluindo diagonal; sem sair dos limites 0–4).
3. Detectar colisões: agrupar criaturas pela posição de destino.
4. Para cada célula com ≥ 2 criaturas:
   - Vencedor = criatura com maior `power`.
   - Empate (mesmo `power`) → todas eliminadas.
   - `is_eliminated = True` nos participantes perdedores.
5. Registrar o `BattleRound` no banco (imutável após criação).
6. Verificar fim de jogo: ≤ 1 criatura ativa → encerrar arena (`status = "finished"`).

---

## Endpoint Contracts

### `POST /arenas/{id}/simulate`

Executa a simulação completa até o fim.

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer (arena owner only) |
| Path param | `id: int` |
| Response 200 | `SimulateResponse` |
| Response 400 | `{"detail": "Arena precisa de pelo menos 2 participantes"}` |
| Response 403 | `{"detail": "Acesso proibido"}` |
| Response 404 | `{"detail": "Arena não encontrada"}` |
| Response 409 | `{"detail": "Arena já finalizada"}` |

### `POST /arenas/{id}/simulate/next-round`

Avança um único round (modo passo a passo).

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer (arena owner only) |
| Path param | `id: int` |
| Response 200 | `NextRoundResponse` |
| Response 400 | `{"detail": "Arena precisa de pelo menos 2 participantes"}` |
| Response 403 | `{"detail": "Acesso proibido"}` |
| Response 404 | `{"detail": "Arena não encontrada"}` |
| Response 409 | `{"detail": "Arena já finalizada"}` |

### `GET /arenas/{id}/scores`

Retorna placar final (disponível mesmo durante a simulação).

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Path param | `id: int` |
| Response 200 | `ScoresResponse` |
| Response 404 | `{"detail": "Arena não encontrada"}` |

### `GET /arenas/{id}/rounds`

Retorna histórico completo de rounds.

| Campo | Valor |
|-------|-------|
| Auth | ✅ JWT Bearer |
| Path param | `id: int` |
| Response 200 | `RoundsHistoryResponse` |
| Response 404 | `{"detail": "Arena não encontrada"}` |
