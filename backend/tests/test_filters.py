import pytest


@pytest.fixture
def tickets(make_ticket, categories, assign, set_status, set_ticket_times, users):
    """Eight tickets with mixed values. Returned as {short name: ticket json}."""
    hardware, software = categories["Hardware"].id, categories["Software"].id
    specs = {
        "jam": ("Printer jam", "Paper stuck inside", hardware, "low"),
        "vpn": ("VPN down", "Cannot connect remotely", software, "urgent"),
        "screen": ("Screen flicker", "Monitor flickers", hardware, "high"),
        "excel": ("Excel crash", "Workbook closes", software, "medium"),
        "keyboard": ("Keyboard broken", "Keys stick", hardware, "low"),
        "mouse": ("Mouse lag", "Cursor jumps", hardware, "medium"),
        "python": ("Install Python", "Need version 3.13", software, "low"),
        "email": ("Email bounce", "Attachment rejected", software, "high"),
    }
    created = {}
    for name, (title, description, category_id, priority) in specs.items():
        created[name] = make_ticket(
            "customer1",
            title=title,
            description=description,
            category_id=category_id,
            priority=priority,
        )
    assign(created["vpn"]["id"], "agent1")
    assign(created["screen"]["id"], "agent1")
    assign(created["excel"]["id"], "agent2")
    set_status(created["vpn"]["id"], "in_progress", "agent1")
    set_ticket_times(created["keyboard"]["id"], hours_ago=100)
    return created


def _ids(response) -> set[int]:
    assert response.status_code == 200, response.text
    return {item["id"] for item in response.json()["items"]}


def _expected(tickets, *names) -> set[int]:
    return {tickets[name]["id"] for name in names}


def test_search_matches_title_and_description(client, auth_headers, tickets):
    headers = auth_headers("agent1")
    assert _ids(client.get("/api/tickets?q=printer", headers=headers)) == _expected(tickets, "jam")
    assert _ids(client.get("/api/tickets?q=FLICKERS", headers=headers)) == _expected(
        tickets, "screen"
    )


def test_filter_by_status(client, auth_headers, tickets):
    response = client.get("/api/tickets?status=in_progress", headers=auth_headers("agent1"))
    assert _ids(response) == _expected(tickets, "vpn")


def test_filter_by_priority(client, auth_headers, tickets):
    response = client.get("/api/tickets?priority=high", headers=auth_headers("agent1"))
    assert _ids(response) == _expected(tickets, "screen", "email")


def test_filter_by_category(client, auth_headers, tickets, categories):
    url = f"/api/tickets?category_id={categories['Software'].id}"
    response = client.get(url, headers=auth_headers("agent1"))
    assert _ids(response) == _expected(tickets, "vpn", "excel", "python", "email")


def test_filter_by_assignee_me_unassigned_and_id(client, auth_headers, tickets, users):
    headers = auth_headers("agent1")
    assert _ids(client.get("/api/tickets?assignee=me", headers=headers)) == _expected(
        tickets, "vpn", "screen"
    )
    assert _ids(client.get("/api/tickets?assignee=unassigned", headers=headers)) == _expected(
        tickets, "jam", "keyboard", "mouse", "python", "email"
    )
    url = f"/api/tickets?assignee={users['agent2'].id}"
    assert _ids(client.get(url, headers=headers)) == _expected(tickets, "excel")


def test_invalid_assignee_filter_returns_422(client, auth_headers, tickets):
    response = client.get("/api/tickets?assignee=nobody", headers=auth_headers("agent1"))
    assert response.status_code == 422
    assert response.json()["detail"] == "Invalid assignee filter"


def test_filter_overdue_only(client, auth_headers, tickets):
    response = client.get("/api/tickets?overdue=true", headers=auth_headers("agent1"))
    assert _ids(response) == _expected(tickets, "keyboard")


def test_combined_filters(client, auth_headers, tickets):
    url = "/api/tickets?priority=low&assignee=unassigned&q=keys"
    assert _ids(client.get(url, headers=auth_headers("agent1"))) == _expected(tickets, "keyboard")


def test_sort_by_priority_desc(client, auth_headers, tickets):
    response = client.get(
        "/api/tickets?sort=-priority&page_size=100", headers=auth_headers("agent1")
    )
    priorities = [item["priority"] for item in response.json()["items"]]
    assert priorities[0] == "urgent"
    assert priorities == ["urgent", "high", "high", "medium", "medium", "low", "low", "low"]


def test_sort_by_due_at_and_title(client, auth_headers, tickets):
    headers = auth_headers("agent1")
    by_due = client.get("/api/tickets?sort=due_at", headers=headers).json()["items"]
    assert by_due[0]["id"] == tickets["keyboard"]["id"]  # due date moved into the past
    by_title = client.get("/api/tickets?sort=title", headers=headers).json()["items"]
    titles = [item["title"] for item in by_title]
    assert titles == sorted(titles)


def test_invalid_sort_returns_422(client, auth_headers):
    assert client.get("/api/tickets?sort=color", headers=auth_headers("agent1")).status_code == 422


def test_pagination_metadata(client, auth_headers, tickets):
    headers = auth_headers("agent1")
    page_two = client.get("/api/tickets?page=2&page_size=3", headers=headers).json()
    assert (page_two["total"], page_two["pages"], page_two["page"], page_two["page_size"]) == (
        8,
        3,
        2,
        3,
    )
    assert len(page_two["items"]) == 3
    beyond = client.get("/api/tickets?page=9&page_size=3", headers=headers).json()
    assert beyond["items"] == []
    assert beyond["total"] == 8


def test_empty_result_has_zero_pages(client, auth_headers):
    body = client.get("/api/tickets", headers=auth_headers("agent1")).json()
    assert (body["total"], body["pages"], body["items"]) == (0, 0, [])


def test_page_size_limit(client, auth_headers):
    response = client.get("/api/tickets?page_size=101", headers=auth_headers("agent1"))
    assert response.status_code == 422
