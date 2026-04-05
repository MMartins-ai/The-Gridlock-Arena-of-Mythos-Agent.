# Data Model: MVP API The Gridlock

**Feature**: `001-gridlock-mvp-api`  
**Phase**: 1 — Design  
**Date**: 2026-04-05

---

## Entities

### User

Titular de conta na plataforma. Ponto de entrada para autenticação.

| Campo | Tipo | Restrições | Notas |
|-------|------|-----------|-------|
| `id` | `INT UNSIGNED` | PK, AUTO_INCREMENT | Identificador único |
| `username` | `VARCHAR(50)` | NOT NULL, UNIQUE | Máx. 50 chars; somente letras, números e `_` |
| `email` | `VARCHAR(255)` | NOT NULL, UNIQUE | Formato e-mail válido |
| `hashed_password` | `VARCHAR(255)` | NOT NULL | bcrypt hash; nunca retornado na API |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Conta desativada recebe 401 |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT NOW() | Imutável após criação |

**Índices**: `idx_users_email (email)`, `idx_users_username (username)`

**Relacionamentos**:
- 1 User → N Creatures (`owner_id`)
- 1 User → N Arenas (`owner_id`)

---

### Creature

Unidade de batalha pertencente a um usuário. Template reutilizável em múltiplas arenas.

| Campo | Tipo | Restrições | Notas |
|-------|------|-----------|-------|
| `id` | `INT UNSIGNED` | PK, AUTO_INCREMENT | |
| `name` | `VARCHAR(100)` | NOT NULL | Nome da criatura; único por owner não requerido (UI concern) |
| `start_row` | `TINYINT UNSIGNED` | NOT NULL | 0–4 (limites do grid 5×5) |
| `start_col` | `TINYINT UNSIGNED` | NOT NULL | 0–4 |
| `power` | `TINYINT UNSIGNED` | NOT NULL, ≥ 1 | Nível de poder na batalha |
| `icon` | `VARCHAR(10)` | NOT NULL | Emoji Unicode para representação visual |
| `owner_id` | `INT UNSIGNED` | NOT NULL, FK → users.id CASCADE DELETE | |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT NOW() | |

**Índices**: `idx_creatures_owner (owner_id)`

**Validações de negócio**:
- `start_row` e `start_col` em `[0, 4]`
- `power >= 1`
- `icon` não vazio

**Relacionamentos**:
- N Creatures → 1 User
- 1 Creature → N ArenaParticipant

---

### Arena

Sessão de batalha. Ciclo de vida: `pending` → `running` → `finished`.

| Campo | Tipo | Restrições | Notas |
|-------|------|-----------|-------|
| `id` | `INT UNSIGNED` | PK, AUTO_INCREMENT | |
| `name` | `VARCHAR(100)` | NOT NULL | |
| `grid_size` | `TINYINT UNSIGNED` | NOT NULL, DEFAULT 5 | Fixo em 5 no MVP |
| `status` | `ENUM('pending','running','finished')` | NOT NULL, DEFAULT 'pending' | Transições: pending→running (1º next-round), running→finished (último round) |
| `owner_id` | `INT UNSIGNED` | NOT NULL, FK → users.id CASCADE DELETE | |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT NOW() | |

**Índices**: `idx_arenas_owner (owner_id)`, `idx_arenas_status (status)`

**Transições de estado**:
```
pending ──[POST /arenas/{id}/next-round ou simulate]──► running
running ──[último round executado]──────────────────────► finished
```

**Relacionamentos**:
- N Arenas → 1 User
- 1 Arena → N ArenaParticipant
- 1 Arena → N BattleRound

---

### ArenaParticipant

Associação entre Creature e Arena com estado de jogo específico dessa arena.

| Campo | Tipo | Restrições | Notas |
|-------|------|-----------|-------|
| `id` | `INT UNSIGNED` | PK, AUTO_INCREMENT | |
| `arena_id` | `INT UNSIGNED` | NOT NULL, FK → arenas.id CASCADE DELETE | |
| `creature_id` | `INT UNSIGNED` | NOT NULL, FK → creatures.id CASCADE DELETE | |
| `moves` | `JSON` | NOT NULL | Array de strings; ex: `["RIGHT","DOWN","RIGHT"]` |
| `current_row` | `TINYINT UNSIGNED` | NOT NULL | Posição atual (sincronizada com posição inicial da creature na criação) |
| `current_col` | `TINYINT UNSIGNED` | NOT NULL | |
| `score` | `SMALLINT UNSIGNED` | NOT NULL, DEFAULT 0 | Pontos acumulados |
| `is_alive` | `BOOLEAN` | NOT NULL, DEFAULT TRUE | Falso → eliminada da arena |

**Índices**: `uq_participant (arena_id, creature_id) UNIQUE`, `idx_participants_arena (arena_id)`

**Validações de negócio**:
- Cada elemento de `moves` deve ser um de: `"UP"`, `"DOWN"`, `"LEFT"`, `"RIGHT"`
- Máx. 3 elementos em `moves` (comprimento ≥ 1, ≤ 3)
- Não é possível adicionar participante se `arena.status != 'pending'`
- Não é possível adicionar a mesma `creature_id` duas vezes na mesma `arena_id`

**Relacionamentos**:
- N ArenaParticipant → 1 Arena
- N ArenaParticipant → 1 Creature

---

### BattleRound

Registro imutável de cada turno da simulação. Nunca editado após criação.

| Campo | Tipo | Restrições | Notas |
|-------|------|-----------|-------|
| `id` | `INT UNSIGNED` | PK, AUTO_INCREMENT | |
| `arena_id` | `INT UNSIGNED` | NOT NULL, FK → arenas.id CASCADE DELETE | |
| `round_number` | `TINYINT UNSIGNED` | NOT NULL | 1-indexed |
| `events` | `JSON` | NOT NULL | Array de movimentos e batalhas do round |
| `board_state` | `JSON` | NOT NULL | Snapshot 5×5 do grid após o round |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT NOW() | |

**Índices**: `idx_rounds_arena (arena_id)`

**Estrutura de `events`** (exemplo):
```json
{
  "movements": [
    {"creature_id": 1, "name": "Dragon", "icon": "🐉", "from": [0,0], "to": [0,1]}
  ],
  "battles": [
    {
      "cell": [0,1],
      "winner_id": 1,
      "winner_points_earned": 3,
      "defeated_ids": [2]
    }
  ]
}
```

**Estrutura de `board_state`** (exemplo):
```json
[
  ["⬜️","🤺","⬜️","⬜️","⬜️"],
  ["👹","⬜️","👿","⬜️","⬜️"],
  ["⬜️","⬜️","⬜️","⬜️","⬜️"],
  ["⬜️","🧙","⬜️","⬜️","⬜️"],
  ["⬜️","⬜️","⬜️","⬜️","⬜️"]
]
```

**Relacionamentos**:
- N BattleRound → 1 Arena

---

## Diagrama de Relacionamentos

```
users
  │ 1
  ├──────────────────────────────────┐
  │ N                                │ N
creatures                          arenas
  │ 1                                │ 1
  │                                  │
  └──── N ──── arena_participants ── ┘
                    │ 1
                    │
               (via arena_id)
                    │
               battle_rounds (N → 1 arenas)
```

---

## Regras de Negócio Críticas

1. **Ownership**: Creature e Arena pertencem a um único usuário. Operações de
   leitura/escrita de outros usuários retornam `403 Forbidden`.

2. **Imutabilidade de BattleRound**: Rounds persistidos nunca são alterados.
   A simulação relê o estado dos participantes e cria novos registros.

3. **Cascade Delete**: Ao deletar um `User`, todas as suas `Creature` e `Arena` são
   removidas em cascata, incluindo `ArenaParticipant` e `BattleRound` associados.

4. **Posição inicial do participante**: Ao criar `ArenaParticipant`, `current_row`
   e `current_col` são copiados de `Creature.start_row` e `Creature.start_col`.

5. **Arena simulada não aceita novos participantes**: Qualquer `status != 'pending'`
   bloqueia `POST /arenas/{id}/participants`.

6. **Creature eliminada permanece no histórico**: `is_alive = False` não remove o
   participante; ele aparece no placar com `score` final e `is_alive: false`.
