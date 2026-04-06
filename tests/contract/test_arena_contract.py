"""T043 — Contract tests for arena schemas."""
import pytest
from pydantic import ValidationError

from app.schemas.arena import ArenaCreate, ParticipantCreate


def test_arena_create_valid():
    a = ArenaCreate(name="Battle Ground")
    assert a.name == "Battle Ground"


def test_arena_create_empty_name():
    with pytest.raises(ValidationError):
        ArenaCreate(name="")


def test_participant_create_valid():
    p = ParticipantCreate(creature_id=1, initial_x=2, initial_y=3)
    assert p.initial_x == 2


def test_participant_create_out_of_bounds_x():
    with pytest.raises(ValidationError):
        ParticipantCreate(creature_id=1, initial_x=5, initial_y=0)


def test_participant_create_out_of_bounds_y():
    with pytest.raises(ValidationError):
        ParticipantCreate(creature_id=1, initial_x=0, initial_y=-1)
