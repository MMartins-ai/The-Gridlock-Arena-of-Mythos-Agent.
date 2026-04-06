"""T044 — Unit tests for ArenaService (grid building, participant mapping)."""
import pytest
from unittest.mock import MagicMock

from app.services.arena_service import ArenaService


def _make_participant(name: str, x: int, y: int, alive: bool = True):
    p = MagicMock()
    p.is_alive = alive
    p.current_x = x
    p.current_y = y
    p.creature = MagicMock()
    p.creature.name = name
    return p


def test_build_grid_empty():
    grid = ArenaService.build_grid([])
    assert len(grid) == 5
    assert all(len(row) == 5 for row in grid)
    assert all(cell == "" for row in grid for cell in row)


def test_build_grid_with_participants():
    participants = [
        _make_participant("Dragon", 0, 0),
        _make_participant("Goblin", 4, 4),
    ]
    grid = ArenaService.build_grid(participants)
    assert grid[0][0] == "Dragon"
    assert grid[4][4] == "Goblin"


def test_build_grid_dead_participant_not_shown():
    participants = [
        _make_participant("Dragon", 0, 0, alive=False),
    ]
    grid = ArenaService.build_grid(participants)
    assert grid[0][0] == ""


def test_to_participant_response_mapping():
    p = MagicMock()
    p.id = 1
    p.creature_id = 10
    p.current_x = 2
    p.current_y = 3
    p.score = 5
    p.is_alive = True
    p.creature = MagicMock()
    p.creature.name = "Dragon"
    p.creature.creature_type = "dragon"
    p.creature.power = 7
    p.creature.health = 100

    result = ArenaService._to_participant_response(p)
    assert result.pos_x == 2
    assert result.pos_y == 3
    assert result.is_eliminated is False
