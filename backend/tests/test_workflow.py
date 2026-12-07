import pytest


def test_full_happy_path(client, auth_headers, make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    assert set_status(ticket["id"], "in_progress", "agent1").status_code == 200
    resolved = set_status(ticket["id"], "resolved", "agent1").json()
    assert resolved["resolved_at"] is not None
    closed = set_status(ticket["id"], "closed", "customer1").json()
    assert closed["status"] == "closed"
    assert closed["closed_at"] is not None
    assert [a["action"] for a in closed["activity"]] == [
        "created",
        "assigned",
        "status_changed",
        "status_changed",
        "status_changed",
    ]


def test_start_work_requires_assignee(make_ticket, set_status):
    ticket = make_ticket("customer1")
    response = set_status(ticket["id"], "in_progress", "admin")
    assert response.status_code == 400
    assert response.json()["detail"] == "Ticket must be assigned before work starts"


@pytest.mark.parametrize(
    ("steps", "target"),
    [
        ([], "resolved"),  # open -> resolved
        ([], "closed"),  # open -> closed
        (["in_progress"], "closed"),
        (["in_progress"], "open"),
        (["in_progress", "resolved", "closed"], "resolved"),
        ([], "open"),
    ],
)
def test_invalid_transition_returns_400(make_ticket, assign, set_status, steps, target):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    for step in steps:
        assert set_status(ticket["id"], step, "admin").status_code == 200
    response = set_status(ticket["id"], target, "admin")
    assert response.status_code == 400
    assert response.json()["detail"].startswith("Invalid status transition from")


def test_agent_not_assigned_cannot_change_status(make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    response = set_status(ticket["id"], "in_progress", "agent2")
    assert response.status_code == 403
    assert response.json()["detail"] == "Only the assigned agent or an admin can change the status"


def test_customer_cannot_start_work(make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    assert set_status(ticket["id"], "in_progress", "customer1").status_code == 403


def _resolve(ticket_id, assign, set_status):
    assign(ticket_id, "agent1")
    set_status(ticket_id, "in_progress", "agent1")
    set_status(ticket_id, "resolved", "agent1")


def test_customer_can_close_resolved_ticket(make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    _resolve(ticket["id"], assign, set_status)
    response = set_status(ticket["id"], "closed", "customer1")
    assert response.status_code == 200
    assert response.json()["status"] == "closed"


def test_customer_can_reopen_resolved_and_closed_ticket(make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    _resolve(ticket["id"], assign, set_status)
    reopened = set_status(ticket["id"], "open", "customer1").json()
    assert reopened["status"] == "open"
    assert reopened["resolved_at"] is None

    set_status(ticket["id"], "in_progress", "agent1")
    set_status(ticket["id"], "resolved", "agent1")
    set_status(ticket["id"], "closed", "customer1")
    reopened = set_status(ticket["id"], "open", "customer1").json()
    assert reopened["status"] == "open"
    assert reopened["resolved_at"] is None
    assert reopened["closed_at"] is None


def test_allowed_transitions_per_role(client, auth_headers, make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")

    def allowed(user: str) -> list[str]:
        url = f"/api/tickets/{ticket['id']}"
        return client.get(url, headers=auth_headers(user)).json()["allowed_transitions"]

    assert allowed("agent1") == ["in_progress"]
    assert allowed("agent2") == []
    assert allowed("customer1") == []

    set_status(ticket["id"], "in_progress", "agent1")
    set_status(ticket["id"], "resolved", "agent1")
    assert allowed("customer1") == ["closed", "open"]
