from conftest import bot, run

import handlers
import views


class Ctx:
    class bot:
        username = "b"


def test_group_address_loads_events_at_once(monkeypatch):
    calls = []

    async def fake_street(city_id, street_id):
        calls.append((city_id, street_id))

    async def nothing(*a, **k):
        return None

    async def panel_title(*a):
        return "G"

    class Bot:
        username = "b"
        send_message = staticmethod(nothing)

    monkeypatch.setattr(handlers, "refresh_street", fake_street)
    monkeypatch.setattr(handlers, "ensure_addr", nothing)
    monkeypatch.setattr(handlers, "send_schedule", nothing)
    monkeypatch.setattr(handlers, "_group_title", panel_title)
    sid, _ = bot.db.add_sub(-100, 10, 20, "84", "5.2", "Місто, вул. X, буд. 84")
    ctx = Ctx()
    ctx.bot = Bot()
    run(handlers.finish_group(ctx, 1, -100, sid, "", "Місто, вул. X, буд. 84", "5.2"))
    assert calls == [(10, 20)]


def test_new_street_loads_accidents_and_plans(monkeypatch):
    calls = []

    class Api:
        async def accidents(self, *a):
            calls.append("acc")
            return []

        async def planned(self, *a):
            calls.append("plan")
            return []

    monkeypatch.setattr(views, "api", Api())
    run(views.refresh_street(10, 20))
    assert calls == ["acc", "plan"]
