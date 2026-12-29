import pytest
from conftest import run

import handlers


class Query:
    def __init__(self, data, message_id):
        self.data, self.answers = data, []
        self.message = type("M", (), {"message_id": message_id})()

    async def answer(self, text=None, **k):
        self.answers.append(text)


@pytest.mark.parametrize("handler,prefix,key", [
    (handlers.picked_city, "city", "cities"),
    (handlers.picked_street, "street", "found_streets"),
    (handlers.picked_house, "house", "found_houses"),
])
@pytest.mark.parametrize("user_data_kind", ["empty", "old_message"])
def test_stale_button_is_ignored(handler, prefix, key, user_data_kind):
    q = Query(f"{prefix}:0", 1)
    update = type("U", (), {"callback_query": q})()
    data = {} if user_data_kind == "empty" else {key: [{"id": 1}], key + "_msg": 2}
    ctx = type("C", (), {"user_data": data})()
    assert run(handler(update, ctx)) is None
    assert "застаріла" in q.answers[0]
