from datetime import datetime

from schedule import SLOT_KEYS, TZ, schedule_text


def test_schedule_text_lists_maybe():
    times = {k: "0" for k in SLOT_KEYS}
    times["14:00"] = "10"
    text = schedule_text({"2026-12-29": times}, "", "5.2", datetime(2026, 12, 29, 9, tzinfo=TZ))
    assert "Можливе відключення з 14:00 до 14:30" in text
