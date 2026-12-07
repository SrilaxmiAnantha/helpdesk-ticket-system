def test_create_ticket_defaults(client, auth_headers, users, make_ticket):
    ticket = make_ticket("customer1", priority="medium")
    assert ticket["status"] == "open"
    assert ticket["priority"] == "medium"
    assert ticket["requester"]["id"] == users["customer1"].id
    assert ticket["assignee"] is None
    assert [a["action"] for a in ticket["activity"]] == ["created"]
    assert ticket["activity"][0]["to_value"] == "open"


def test_create_ticket_unknown_category_returns_400(client, auth_headers, categories):
    response = client.post(
        "/api/tickets",
        json={"title": "Broken thing", "description": "Help", "category_id": 999},
        headers=auth_headers("customer1"),
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Category not found"


def test_create_ticket_validation(client, auth_headers, categories):
    response = client.post(
        "/api/tickets",
        json={"title": "ab", "description": "Help", "category_id": categories["Hardware"].id},
        headers=auth_headers("customer1"),
    )
    assert response.status_code == 422


def test_get_ticket_detail_includes_comments_and_activity(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    client.post(
        f"/api/tickets/{ticket['id']}/comments",
        json={"body": "Any news?"},
        headers=auth_headers("customer1"),
    )
    detail = client.get(f"/api/tickets/{ticket['id']}", headers=auth_headers("customer1")).json()
    assert [c["body"] for c in detail["comments"]] == ["Any news?"]
    assert detail["comments"][0]["author"]["full_name"] == "Customer One"
    assert len(detail["activity"]) == 1
    assert detail["category"]["name"] == "Hardware"


def test_customer_can_edit_own_open_ticket(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    response = client.patch(
        f"/api/tickets/{ticket['id']}",
        json={"title": "Printer jams constantly", "description": "Jams on every page."},
        headers=auth_headers("customer1"),
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Printer jams constantly"
    assert response.json()["description"] == "Jams on every page."


def test_customer_cannot_edit_ticket_after_work_started(
    client, auth_headers, make_ticket, assign, set_status
):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    set_status(ticket["id"], "in_progress", "agent1")
    response = client.patch(
        f"/api/tickets/{ticket['id']}",
        json={"title": "New title"},
        headers=auth_headers("customer1"),
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Ticket can only be edited while it is open"


def test_agent_can_change_priority_and_category(client, auth_headers, make_ticket, categories):
    ticket = make_ticket("customer1", priority="low")
    response = client.patch(
        f"/api/tickets/{ticket['id']}",
        json={"priority": "urgent", "category_id": categories["Software"].id},
        headers=auth_headers("agent1"),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["priority"] == "urgent"
    assert body["category"]["name"] == "Software"
    changes = [a for a in body["activity"] if a["action"] == "priority_changed"]
    assert [(c["from_value"], c["to_value"]) for c in changes] == [("low", "urgent")]


def test_assign_ticket_records_activity(client, make_ticket, assign):
    ticket = make_ticket("customer1")
    response = assign(ticket["id"], "agent1")
    assert response.status_code == 200
    body = response.json()
    assert body["assignee"]["full_name"] == "Agent One"
    last = body["activity"][-1]
    assert (last["action"], last["from_value"], last["to_value"]) == (
        "assigned",
        "Unassigned",
        "Agent One",
    )


def test_assign_to_customer_returns_400(make_ticket, assign):
    ticket = make_ticket("customer1")
    response = assign(ticket["id"], "customer2")
    assert response.status_code == 400
    assert response.json()["detail"] == "Assignee must be an active agent or admin"


def test_assign_to_inactive_agent_returns_400(client, make_ticket, assign, db, users):
    users["agent2"].is_active = False
    db.add(users["agent2"])
    db.commit()
    ticket = make_ticket("customer1")
    assert assign(ticket["id"], "agent2").status_code == 400


def test_unassign_in_progress_ticket_returns_400(make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    set_status(ticket["id"], "in_progress", "agent1")
    response = assign(ticket["id"], None)
    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot unassign a ticket that is in progress"


def test_assigning_same_agent_again_adds_no_activity(make_ticket, assign):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    response = assign(ticket["id"], "agent1")
    assert len([a for a in response.json()["activity"] if a["action"] == "assigned"]) == 1


def test_cannot_assign_closed_ticket(make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    for new_status in ("in_progress", "resolved", "closed"):
        assert set_status(ticket["id"], new_status, "agent1").status_code == 200
    response = assign(ticket["id"], "agent2")
    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot assign a closed ticket"


def test_admin_deletes_ticket(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    url = f"/api/tickets/{ticket['id']}"
    assert client.delete(url, headers=auth_headers("admin")).status_code == 204
    assert client.get(url, headers=auth_headers("admin")).status_code == 404


def test_get_missing_ticket_returns_404(client, auth_headers):
    assert client.get("/api/tickets/9999", headers=auth_headers("admin")).status_code == 404
