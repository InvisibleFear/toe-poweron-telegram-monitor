from datetime import datetime, timedelta

from conftest import bot, run

import jobs
import views

KEY = "grp|5.2"


def _sub():
    sid, _ = bot.db.add_sub(5, 10, 20, "84", "5.2", "Місто, вул. X, буд. 84")
    return bot.db.sub(5, sid)


def _event(kind, end):
    now = datetime.now(bot.TZ)
    f = "%Y-%m-%dT%H:%M"
    return {"id": f"{kind}:1", "kind": kind, "city_id": 10, "street_id": 20, "buildings": "84",
            "start": (now - timedelta(hours=3)).strftime(f), "end": (now + end).strftime(f), "comment": ""}


def test_overdue_accident_still_shown():
    sub = _sub()
    bot.db.put_events([_event("acc", -timedelta(minutes=30))])
    assert "очікуваний час минув" in views.events_lines(sub, datetime.now(bot.TZ))[0]


def test_cancelled_plan_disappears(monkeypatch):
    class NoEvents:
        async def planned(self, *a):
            return []

        async def accidents(self, *a):
            return []

    monkeypatch.setattr(jobs, "api", NoEvents())
    monkeypatch.setattr(views, "api", NoEvents())
    sub = _sub()
    bot.db.put_events([_event("plan", timedelta(hours=5))])
    bot.db.meta_set("planned_at", "")
    run(jobs.events_job(None))
    assert not views.sub_events(sub, datetime.now(bot.TZ))


def test_removed_schedule_needs_two_checks(monkeypatch):
    class Empty:
        async def schedule(self, *a):
            return {}

    monkeypatch.setattr(views, "api", Empty())
    day = str(datetime.now(bot.TZ).date())
    bot.db.put_day(KEY, day, "h", {"10:00": "1"})
    bot.db.mark_addr(KEY)
    assert run(views.refresh_addr(10, 20, "84", "5.2")) == []
    assert run(views.refresh_addr(10, 20, "84", "5.2")) == [(day, "removed")]
    assert not bot.db.get_days(KEY)
    item = jobs.queue_broadcast(KEY, [(day, "removed")], datetime.now(bot.TZ))
    assert item["urgent"] and "Графік прибрано" in item["header"]


def test_overdue_alert_says_time_passed(monkeypatch):
    sent = []

    async def nothing(*a):
        return None

    async def fake_send(ctx, chat_id, text, **k):
        sent.append(text)

    monkeypatch.setattr(jobs, "refresh_accidents", nothing)
    monkeypatch.setattr(jobs, "refresh_planned", nothing)
    monkeypatch.setattr(jobs, "safe_send", fake_send)
    _sub()
    bot.db.put_events([_event("acc", -timedelta(minutes=30))])
    run(jobs.events_job(None))
    assert "минув" in sent[0] and "орієнтовно" not in sent[0]
