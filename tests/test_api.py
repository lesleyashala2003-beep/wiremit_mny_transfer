from decimal import Decimal
from contextlib import contextmanager
from fastapi.testclient import TestClient
import app.main as main_module

client = TestClient(main_module.app)


class FakeCursor:
    def __init__(self, state):
        self.state = state
        self._result = None

    def execute(self, query, params=None):
        q = " ".join(query.split()).upper()
        if "SELECT 1" in q:
            self._result = (1,)
        elif "SELECT ID FROM CUSTOMERS" in q:
            cid = params[0]
            self._result = {"id": cid} if cid in self.state["customers"] else None
        elif "SELECT ID FROM RECIPIENTS" in q:
            rid, cid = params
            self._result = {"id": rid} if self.state["recipients"].get(rid) == cid else None
        elif "INSERT INTO TRANSFERS" in q:
            cid, rid, amt, fee, total = params
            row = {
                "id": 99,
                "customer_id": cid,
                "recipient_id": rid,
                "amount": Decimal(str(amt)),
                "fee": Decimal(str(fee)),
                "total": Decimal(str(total)),
                "status": "PENDING",
                "created_at": "2026-12-09T12:00:00Z",
            }
            self.state["transfers"][99] = row
            self._result = row

    def fetchone(self):
        return self._result

    def fetchall(self):
        return list(self.state["transfers"].values())

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


class FakeConn:
    def __init__(self, state):
        self.state = state

    def cursor(self):
        return FakeCursor(self.state)

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass


def test_create_transfer_valid(monkeypatch):
    state = {"customers": {1}, "recipients": {1: 1}, "transfers": {}}

    @contextmanager
    def fake_get_connection():
        yield FakeConn(state)

    monkeypatch.setattr(main_module, "get_connection", fake_get_connection)

    res = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": 100})
    assert res.status_code == 201
    data = res.json()
    assert data["status"] == "PENDING"
    assert Decimal(str(data["fee"])) == Decimal("3.00")
    assert Decimal(str(data["total"])) == Decimal("103.00")


def test_create_transfer_invalid_amount_returns_400(monkeypatch):
    state = {"customers": {1}, "recipients": {1: 1}, "transfers": {}}

    @contextmanager
    def fake_get_connection():
        yield FakeConn(state)

    monkeypatch.setattr(main_module, "get_connection", fake_get_connection)

    res = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": 5})
    assert res.status_code == 400
    assert "between" in res.json()["detail"].lower()