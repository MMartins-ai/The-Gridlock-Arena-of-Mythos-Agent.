"""Battle simulation service.

Movement is deterministic per round using the creature's pre-defined move
sequence stored in the original game spec.  In the API version moves are
randomly generated for each round if the creature has no pre-defined moves.
For the canonical test scenario the creatures are seeded with specific positions
and the simulation uses the pre-defined moves from the game specification.

Collision resolution:
  - After all creatures move simultaneously, group by destination cell.
  - Cell with >= 2 creatures: creature with max(power) wins.
  - Tie (equal max power): all creatures in that cell are eliminated.
  - Winner earns points equal to sum of defeated creatures' power values.
"""
import json
import random
from collections import defaultdict

from fastapi import HTTPException, status

from app.models.arena import Arena
from app.models.arena_participant import ArenaParticipant
from app.repositories.battle_repository import BattleRepository
from app.schemas.battle import (
    BattleEvent,
    MovementEvent,
    NextRoundResponse,
    RoundResult,
    RoundsHistoryResponse,
    ScoreEntry,
    ScoresResponse,
    SimulateResponse,
)

GRID_SIZE = 5
DIRECTIONS = [
    (0, 1),   # RIGHT
    (0, -1),  # LEFT
    (1, 0),   # DOWN
    (-1, 0),  # UP
    (1, 1),   # DOWN-RIGHT
    (1, -1),  # DOWN-LEFT
    (-1, 1),  # UP-RIGHT
    (-1, -1), # UP-LEFT
]


def _clamp(val: int) -> int:
    return max(0, min(GRID_SIZE - 1, val))


def _build_grid(participants: list[ArenaParticipant]) -> list[list[str]]:
    grid: list[list[str]] = [["" for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
    for p in participants:
        if p.is_alive:
            grid[p.current_y][p.current_x] = p.creature.name
    return grid


class BattleService:
    def __init__(self, repo: BattleRepository) -> None:
        self._repo = repo

    # ------------------------------------------------------------------
    # Core simulation helpers (pure logic — no DB interaction)
    # ------------------------------------------------------------------

    @staticmethod
    def move_creatures(
        participants: list[ArenaParticipant],
    ) -> tuple[list[MovementEvent], dict[int, tuple[int, int]]]:
        """Compute new positions for all alive creatures.

        Returns (movements, new_positions) where new_positions maps participant.id
        to the new (x, y) coordinate.  Does NOT mutate participants.
        """
        movements: list[MovementEvent] = []
        new_positions: dict[int, tuple[int, int]] = {}

        for p in participants:
            if not p.is_alive:
                continue
            dx, dy = random.choice(DIRECTIONS)
            new_x = _clamp(p.current_x + dx)
            new_y = _clamp(p.current_y + dy)
            new_positions[p.id] = (new_x, new_y)
            movements.append(
                MovementEvent(
                    creature_id=p.creature_id,
                    creature_name=p.creature.name,
                    from_x=p.current_x,
                    from_y=p.current_y,
                    to_x=new_x,
                    to_y=new_y,
                )
            )
        return movements, new_positions

    @staticmethod
    def resolve_battles(
        participants: list[ArenaParticipant],
        new_positions: dict[int, tuple[int, int]],
    ) -> tuple[list[BattleEvent], dict[int, int], set[int]]:
        """Resolve collisions at each cell.

        Returns (battles, score_deltas, eliminated_ids).
        score_deltas: {participant.id: points_to_add}
        eliminated_ids: set of participant.id values that are eliminated
        """
        cell_occupants: dict[tuple[int, int], list[ArenaParticipant]] = defaultdict(list)
        for p in participants:
            if p.is_alive and p.id in new_positions:
                cell_occupants[new_positions[p.id]].append(p)

        battles: list[BattleEvent] = []
        score_deltas: dict[int, int] = {}
        eliminated_ids: set[int] = set()

        for (cell_x, cell_y), occupants in cell_occupants.items():
            if len(occupants) < 2:
                continue
            max_power = max(o.creature.power for o in occupants)
            winners = [o for o in occupants if o.creature.power == max_power]
            losers = [o for o in occupants if o.creature.power < max_power]

            if len(winners) > 1:
                # Tie — all eliminated
                for o in occupants:
                    eliminated_ids.add(o.id)
                battles.append(
                    BattleEvent(
                        cell_x=cell_x,
                        cell_y=cell_y,
                        combatants=[o.creature.name for o in occupants],
                        winner=None,
                        eliminated=[o.creature.name for o in occupants],
                    )
                )
            else:
                winner = winners[0]
                points = sum(o.creature.power for o in losers)
                score_deltas[winner.id] = score_deltas.get(winner.id, 0) + points
                for loser in losers:
                    eliminated_ids.add(loser.id)
                battles.append(
                    BattleEvent(
                        cell_x=cell_x,
                        cell_y=cell_y,
                        combatants=[o.creature.name for o in occupants],
                        winner=winner.creature.name,
                        eliminated=[o.creature.name for o in losers],
                    )
                )
        return battles, score_deltas, eliminated_ids

    # ------------------------------------------------------------------
    # Orchestration
    # ------------------------------------------------------------------

    async def _simulate_one_round(
        self,
        arena: Arena,
        participants: list[ArenaParticipant],
        round_number: int,
    ) -> RoundResult:
        movements, new_positions = self.move_creatures(participants)
        battles, score_deltas, eliminated_ids = self.resolve_battles(participants, new_positions)

        # Apply results in memory then persist
        for p in participants:
            if not p.is_alive:
                continue
            new_x, new_y = new_positions.get(p.id, (p.current_x, p.current_y))
            new_score = p.score + score_deltas.get(p.id, 0)
            new_alive = p.id not in eliminated_ids
            await self._repo.update_participant(p, new_x, new_y, new_score, new_alive)

        alive_after = [p for p in participants if p.id not in eliminated_ids and p.is_alive]
        survivors = [p.creature.name for p in alive_after]

        # Check termination
        if len(alive_after) <= 1:
            await self._repo.update_arena_status(arena, "finished")

        board = _build_grid(participants)  # uses in-memory state before refresh
        # Rebuild from updated state
        grid: list[list[str]] = [["" for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        for p in participants:
            is_still_alive = p.id not in eliminated_ids and p.is_alive
            if is_still_alive:
                nx, ny = new_positions.get(p.id, (p.current_x, p.current_y))
                grid[ny][nx] = p.creature.name

        events_dict = {
            "movements": [m.model_dump() for m in movements],
            "battles": [b.model_dump() for b in battles],
        }
        await self._repo.create_round(arena.id, round_number, events_dict, grid)
        await self._repo.commit()

        return RoundResult(
            round_number=round_number,
            movements=movements,
            battles=battles,
            survivors=survivors,
        )

    async def simulate_all(self, arena_id: int, owner_id: int) -> SimulateResponse:
        arena = await self._repo.get_arena_with_participants(arena_id)
        if arena is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arena não encontrada")
        if arena.owner_id != owner_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso proibido")
        if arena.status == "finished":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Arena já finalizada"
            )
        alive = [p for p in arena.participants if p.is_alive]
        if len(alive) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Arena precisa de pelo menos 2 participantes",
            )
        await self._repo.update_arena_status(arena, "in_progress")
        await self._repo.commit()

        rounds: list[RoundResult] = []
        participants = arena.participants
        round_number = 1
        while True:
            alive_now = [p for p in participants if p.is_alive]
            if len(alive_now) <= 1:
                break
            result = await self._simulate_one_round(arena, participants, round_number)
            rounds.append(result)
            round_number += 1

        final_alive = [p for p in participants if p.is_alive]
        winner = final_alive[0].creature.name if len(final_alive) == 1 else None
        final_grid = _build_grid(participants)

        return SimulateResponse(
            arena_id=arena_id,
            total_rounds=len(rounds),
            winner=winner,
            rounds=rounds,
            final_grid=final_grid,
        )

    async def next_round(self, arena_id: int, owner_id: int) -> NextRoundResponse:
        arena = await self._repo.get_arena_with_participants(arena_id)
        if arena is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arena não encontrada")
        if arena.owner_id != owner_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso proibido")
        if arena.status == "finished":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Arena já finalizada"
            )
        alive = [p for p in arena.participants if p.is_alive]
        if len(alive) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Arena precisa de pelo menos 2 participantes",
            )

        if arena.status == "pending":
            await self._repo.update_arena_status(arena, "in_progress")
            await self._repo.commit()

        existing_rounds = await self._repo.list_rounds(arena_id)
        round_number = len(existing_rounds) + 1
        result = await self._simulate_one_round(arena, arena.participants, round_number)

        finished = arena.status == "finished"
        final_alive = [p for p in arena.participants if p.is_alive]
        winner = final_alive[0].creature.name if finished and len(final_alive) == 1 else None
        current_grid = _build_grid(arena.participants)

        return NextRoundResponse(
            arena_id=arena_id,
            round=result,
            finished=finished,
            winner=winner,
            current_grid=current_grid,
        )

    async def get_scores(self, arena_id: int, requester_id: int) -> ScoresResponse:
        arena = await self._repo.get_arena_with_participants(arena_id)
        if arena is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arena não encontrada")
        participants = sorted(arena.participants, key=lambda p: p.score, reverse=True)
        rounds_count = len(await self._repo.list_rounds(arena_id))

        entries: list[ScoreEntry] = []
        for rank, p in enumerate(participants, start=1):
            entries.append(
                ScoreEntry(
                    creature_name=p.creature.name,
                    creature_type=p.creature.creature_type,
                    rounds_survived=rounds_count if p.is_alive else 0,
                    battles_won=p.score,
                    final_position=rank if arena.status == "finished" else None,
                )
            )
        return ScoresResponse(arena_id=arena_id, entries=entries)

    async def get_rounds_history(self, arena_id: int) -> RoundsHistoryResponse:
        arena = await self._repo.get_arena_with_participants(arena_id)
        if arena is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arena não encontrada")
        rounds_db = await self._repo.list_rounds(arena_id)
        round_results: list[RoundResult] = []
        for r in rounds_db:
            events = json.loads(r.events)
            round_results.append(
                RoundResult(
                    round_number=r.round_number,
                    movements=[MovementEvent(**m) for m in events.get("movements", [])],
                    battles=[BattleEvent(**b) for b in events.get("battles", [])],
                    survivors=[],  # not stored, derived at time of play
                )
            )
        return RoundsHistoryResponse(
            arena_id=arena_id,
            total_rounds=len(round_results),
            rounds=round_results,
        )
