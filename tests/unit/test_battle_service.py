"""T053-T055 — Unit tests for BattleService simulation logic."""
import pytest
from unittest.mock import MagicMock, AsyncMock

from app.services.battle_service import BattleService


def _make_participant(pid: int, name: str, power: int, x: int, y: int, alive: bool = True):
    p = MagicMock()
    p.id = pid
    p.creature_id = pid * 10
    p.current_x = x
    p.current_y = y
    p.score = 0
    p.is_alive = alive
    p.creature = MagicMock()
    p.creature.name = name
    p.creature.power = power
    return p


# --- move_creatures ---

def test_move_creatures_returns_movement_events():
    participants = [
        _make_participant(1, "Dragon", 7, 0, 0),
        _make_participant(2, "Goblin", 3, 4, 4),
    ]
    movements, new_positions = BattleService.move_creatures(participants)
    assert len(movements) == 2
    assert len(new_positions) == 2
    # positions must remain in [0,4]
    for pid, (nx, ny) in new_positions.items():
        assert 0 <= nx <= 4
        assert 0 <= ny <= 4


def test_move_creatures_skips_dead():
    participants = [
        _make_participant(1, "Dragon", 7, 0, 0, alive=False),
        _make_participant(2, "Goblin", 3, 4, 4),
    ]
    movements, new_positions = BattleService.move_creatures(participants)
    assert len(movements) == 1
    assert 1 not in new_positions


# --- resolve_battles ---

def test_resolve_battles_winner_gets_points():
    p1 = _make_participant(1, "Dragon", 7, 2, 2)
    p2 = _make_participant(2, "Goblin", 3, 2, 2)
    new_positions = {1: (2, 2), 2: (2, 2)}  # same cell
    battles, score_deltas, eliminated = BattleService.resolve_battles([p1, p2], new_positions)
    assert len(battles) == 1
    assert 2 in eliminated
    assert 1 not in eliminated
    assert score_deltas.get(1) == 3  # Goblin's power


def test_resolve_battles_tie_all_eliminated():
    p1 = _make_participant(1, "Dragon", 5, 1, 1)
    p2 = _make_participant(2, "Goblin", 5, 1, 1)
    new_positions = {1: (1, 1), 2: (1, 1)}
    battles, score_deltas, eliminated = BattleService.resolve_battles([p1, p2], new_positions)
    assert 1 in eliminated
    assert 2 in eliminated
    assert battles[0].winner is None


def test_resolve_battles_no_collision():
    p1 = _make_participant(1, "Dragon", 7, 0, 0)
    p2 = _make_participant(2, "Goblin", 3, 4, 4)
    new_positions = {1: (0, 1), 2: (4, 3)}  # different cells
    battles, score_deltas, eliminated = BattleService.resolve_battles([p1, p2], new_positions)
    assert battles == []
    assert eliminated == set()
