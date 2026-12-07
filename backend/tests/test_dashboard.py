from datetime import date

from app.time_utils import utcnow


def _dashboard(client, auth_headers, user: str) -> dict:
    response = client.get("/api/dashboard", headers=auth_headers(user))
    assert response.status_code == 200, response.text
    return response.json()


def test_dashboard_counts_by_status_and_priority(
    client, auth_headers, make_ticket, assign, set_status
):
    make_ticket("customer1", priority="low")
    working = make_ticket("customer1", priority="urgent")
    assign(working["id"], "agent1")
    set_status(working["id"], "in_progress", "agent1")
    data = _dashboard(client, auth_headers, "admin")
    assert data["total"] == 2
    assert data["by_status"] == {"open": 1, "in_progress": 1, "resolved": 0, "closed": 0}
    assert data["by_priority"] == {"low": 1, "medium": 0, "high": 0, "urgent": 1}


def test_dashboard_overdue_count(client, auth_headers, make_ticket, set_ticket_times):
    late = make_ticket("customer1")
    make_ticket("customer1")
    set_ticket_times(late["id"], hours_ago=100)
    assert _dashboard(client, auth_headers, "admin")["overdue"] == 1


def test_created_per_day_has_14_days_and_counts_today(client, auth_headers, make_ticket):
    make_ticket("customer1")
    make_ticket("customer1")
    days = _dashboard(client, auth_headers, "admin")["created_per_day"]
    assert len(days) == 14
    assert days[-1] == {"date": utcnow().date().isoformat(), "count": 2}
    assert date.fromisoformat(days[0]["date"]) < date.fromisoformat(days[-1]["date"])
    assert sum(day["count"] for day in days[:-1]) == 0


def test_avg_resolution_hours(client, auth_headers, make_ticket, set_ticket_times):
    assert _dashboard(client, auth_headers, "admin")["avg_resolution_hours"] is None
    ticket = make_ticket("customer1")
    set_ticket_times(ticket["id"], hours_ago=20, resolved_after_hours=10)
    assert _dashboard(client, auth_headers, "admin")["avg_resolution_hours"] == 10.0


def test_customer_dashboard_is_scoped_to_own_tickets(client, auth_headers, make_ticket):
    make_ticket("customer1")
    make_ticket("customer2")
    make_ticket("customer2")
    assert _dashboard(client, auth_headers, "customer1")["total"] == 1
    assert _dashboard(client, auth_headers, "customer2")["total"] == 2
    assert _dashboard(client, auth_headers, "admin")["total"] == 3


def test_my_queue_for_agent(
    client, auth_headers, make_ticket, assign, set_status, set_ticket_times
):
    later = make_ticket("customer1", priority="low")
    sooner = make_ticket("customer1", priority="urgent")
    done = make_ticket("customer1")
    other = make_ticket("customer1")
    for ticket in (later, sooner, done):
        assign(ticket["id"], "agent1")
    assign(other["id"], "agent2")
    set_status(done["id"], "in_progress", "agent1")
    set_status(done["id"], "resolved", "agent1")
    queue = _dashboard(client, auth_headers, "agent1")["my_queue"]
    assert [item["id"] for item in queue] == [sooner["id"], later["id"]]


def test_my_queue_empty_for_customer(client, auth_headers, make_ticket):
    make_ticket("customer1")
    assert _dashboard(client, auth_headers, "customer1")["my_queue"] == []
