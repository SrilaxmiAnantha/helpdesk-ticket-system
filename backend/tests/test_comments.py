def _comment(client, headers, ticket_id, body="Hello", internal=False):
    return client.post(
        f"/api/tickets/{ticket_id}/comments",
        json={"body": body, "is_internal": internal},
        headers=headers,
    )


def _comments(client, headers, ticket_id):
    return client.get(f"/api/tickets/{ticket_id}", headers=headers).json()["comments"]


def test_customer_adds_public_comment(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    response = _comment(client, auth_headers("customer1"), ticket["id"], "Please hurry")
    assert response.status_code == 201
    body = response.json()
    assert body["body"] == "Please hurry"
    assert body["is_internal"] is False
    assert body["author"]["full_name"] == "Customer One"


def test_customer_cannot_add_internal_note(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    response = _comment(client, auth_headers("customer1"), ticket["id"], internal=True)
    assert response.status_code == 403
    assert response.json()["detail"] == "Customers cannot create internal notes"


def test_agent_adds_internal_note(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    response = _comment(client, auth_headers("agent1"), ticket["id"], "Check logs", internal=True)
    assert response.status_code == 201
    assert response.json()["is_internal"] is True


def test_internal_notes_hidden_from_customer(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    _comment(client, auth_headers("agent1"), ticket["id"], "Secret note", internal=True)
    _comment(client, auth_headers("agent1"), ticket["id"], "Public reply")
    bodies = [c["body"] for c in _comments(client, auth_headers("customer1"), ticket["id"])]
    assert bodies == ["Public reply"]


def test_internal_notes_visible_to_agent_and_admin(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    _comment(client, auth_headers("agent1"), ticket["id"], "Secret note", internal=True)
    for user in ("agent1", "admin"):
        bodies = [c["body"] for c in _comments(client, auth_headers(user), ticket["id"])]
        assert bodies == ["Secret note"]


def test_cannot_comment_on_closed_ticket(client, auth_headers, make_ticket, assign, set_status):
    ticket = make_ticket("customer1")
    assign(ticket["id"], "agent1")
    for new_status in ("in_progress", "resolved", "closed"):
        set_status(ticket["id"], new_status, "agent1")
    response = _comment(client, auth_headers("customer1"), ticket["id"])
    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot comment on a closed ticket"


def test_customer_cannot_comment_on_other_customers_ticket(client, auth_headers, make_ticket):
    ticket = make_ticket("customer2")
    assert _comment(client, auth_headers("customer1"), ticket["id"]).status_code == 404


def test_empty_comment_returns_422(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    assert _comment(client, auth_headers("customer1"), ticket["id"], body="   ").status_code == 422
    assert _comment(client, auth_headers("customer1"), ticket["id"], body="").status_code == 422
