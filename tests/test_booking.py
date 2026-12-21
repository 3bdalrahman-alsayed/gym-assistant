import pytest
from app import booking, config

SLOT = ("Ahmed Samir", "Sunday", "18:00", "Omar", "01012345678")


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "t.db"))


def test_book_once_only():
    assert booking.book(*SLOT).startswith("GYM-")
    with pytest.raises(ValueError):
        booking.book(*SLOT)


def test_bad_phone_is_rejected():
    with pytest.raises(ValueError):
        booking.book(*SLOT[:4], "123")


def test_booked_slot_disappears():
    booking.book(*SLOT)
    assert not any(s["trainer"] == SLOT[0] and s["time"] == SLOT[2] for s in booking.free_slots("sunday"))
