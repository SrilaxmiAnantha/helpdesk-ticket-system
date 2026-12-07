from datetime import datetime, timedelta

import pytest


def _parse(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@pytest.mark.parametrize(
    ("priority", "hours"), [("urgent", 4), ("high", 8), ("medium", 24), ("low", 72)]
)
def test_due_at_matches_priority(make_ticket, priority, hours):
    ticket = make_ticket("customer1", priority=priority)
    delta = _parse(ticket["due_at"]) - _parse(ticket["created_at"])
    assert delta == timedelta(hours=hours)


def test_priority_change_recomputes_due_at(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1", priority="low")
    response = client.patch(
        f"/api/tickets/{ticket['id']}", json={"priority": "urgent"}, headers=auth_headers("agent1")
    )
    body = response.json()
    assert _parse(body["due_at"]) - _parse(body["created_at"]) == timedelta(hours=4)


def test_ticket_past_due_is_overdue(client, auth_headers, make_ticket, set_ticket_times):
    ticket = make_ticket("customer1")
    assert ticket["is_overdue"] is False
    set_ticket_times(ticket["id"], hours_ago=48)
    detail = client.get(f"/api/tickets/{ticket['id']}", headers=auth_headers("agent1")).json()
    assert detail["is_overdue"] is True


def test_resolved_ticket_is_never_overdue(
    client, auth_headers, make_ticket, assign, set_status, set_ticket_times
):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    set_status(ticket["id"], "in_progress", "agent1")
    set_status(ticket["id"], "resolved", "agent1")
    set_ticket_times(ticket["id"], hours_ago=48)
    detail = client.get(f"/api/tickets/{ticket['id']}", headers=auth_headers("agent1")).json()
    assert detail["is_overdue"] is False


def test_reopen_keeps_original_due_at(client, auth_headers, make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    set_status(ticket["id"], "in_progress", "agent1")
    set_status(ticket["id"], "resolved", "agent1")
    reopened = set_status(ticket["id"], "open", "customer1").json()
    assert reopened["due_at"] == ticket["due_at"]
