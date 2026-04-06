from pydantic import BaseModel, ConfigDict


class MovementEvent(BaseModel):
    creature_id: int
    creature_name: str
    from_x: int
    from_y: int
    to_x: int
    to_y: int


class BattleEvent(BaseModel):
    cell_x: int
    cell_y: int
    combatants: list[str]
    winner: str | None  # None = all eliminated (tie)
    eliminated: list[str]


class RoundResult(BaseModel):
    round_number: int
    movements: list[MovementEvent]
    battles: list[BattleEvent]
    survivors: list[str]


class SimulateResponse(BaseModel):
    arena_id: int
    total_rounds: int
    winner: str | None  # None = no survivors
    rounds: list[RoundResult]
    final_grid: list[list[str]]


class NextRoundResponse(BaseModel):
    arena_id: int
    round: RoundResult
    finished: bool
    winner: str | None
    current_grid: list[list[str]]


class ScoreEntry(BaseModel):
    creature_name: str
    creature_type: str
    rounds_survived: int
    battles_won: int
    final_position: int | None  # 1 = champion, None = not ranked


class ScoresResponse(BaseModel):
    arena_id: int
    entries: list[ScoreEntry]


class RoundsHistoryResponse(BaseModel):
    arena_id: int
    total_rounds: int
    rounds: list[RoundResult]
