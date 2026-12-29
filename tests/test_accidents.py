import asyncio

from toe_api import ToeApi


def test_accidents_uses_current_endpoint():
    api, calls = ToeApi(), []

    async def fake(path, params, headers=None):
        calls.append((path, params))
        return {"hydra:totalItems": 1, "hydra:member": [
            {"id": 7, "dateEvent": "2026-12-29T11:17:00+00:00",
             "datePlanIn": "2026-12-29T16:00:00+00:00", "buildingNames": "1, 3"}]}

    api._get = fake
    [e] = asyncio.run(api.accidents(22039, 40014))
    assert calls[0][0] == "/pw_accidents"
    assert (calls[0][1]["city.id"], calls[0][1]["street.id"]) == (22039, 40014)
    assert (e["street_id"], e["start"], e["end"]) == (40014, "2026-12-29T11:17", "2026-12-29T16:00")
