"""T033 — Contract tests for creature schemas."""
import pytest
from pydantic import ValidationError

from app.schemas.creature import CreatureCreate, CreatureUpdate


def test_creature_create_valid():
    c = CreatureCreate(name="Dragon", creature_type="Dragon", power=7, health=100)
    assert c.creature_type == "Dragon"


def test_creature_create_invalid_type():
    with pytest.raises(ValidationError):
        CreatureCreate(name="X", creature_type="unicorn", power=5, health=50)


def test_creature_create_power_bounds():
    with pytest.raises(ValidationError):
        CreatureCreate(name="X", creature_type="Dragon", power=0, health=50)
    with pytest.raises(ValidationError):
        CreatureCreate(name="X", creature_type="Dragon", power=101, health=50)


def test_creature_create_health_bounds():
    with pytest.raises(ValidationError):
        CreatureCreate(name="X", creature_type="Dragon", power=5, health=0)
    with pytest.raises(ValidationError):
        CreatureCreate(name="X", creature_type="Dragon", power=5, health=501)


def test_creature_update_all_optional():
    u = CreatureUpdate()
    assert u.name is None
    assert u.power is None
