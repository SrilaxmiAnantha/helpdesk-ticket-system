def test_customer_lists_only_own_tickets(client, auth_headers, make_ticket):
    own = make_ticket("customer1")
    make_ticket("customer2")
    response = client.get("/api/tickets", headers=auth_headers("customer1"))
    assert [item["id"] for item in response.json()["items"]] == [own["id"]]


def test_customer_cannot_view_other_customers_ticket(client, auth_headers, make_ticket):
    ticket = make_ticket("customer2")
    response = client.get(f"/api/tickets/{ticket['id']}", headers=auth_headers("customer1"))
    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"


def test_agent_sees_all_tickets(client, auth_headers, make_ticket):
    make_ticket("customer1")
    make_ticket("customer2")
    response = client.get("/api/tickets", headers=auth_headers("agent1"))
    assert response.json()["total"] == 2


def test_customer_cannot_assign(client, make_ticket, assign):
    ticket = make_ticket("customer1")
    assert assign(ticket["id"], "agent1", as_user="customer1").status_code == 403


def test_customer_cannot_change_priority(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    response = client.patch(
        f"/api/tickets/{ticket['id']}",
        json={"priority": "urgent"},
        headers=auth_headers("customer1"),
    )
    assert response.status_code == 403


def test_customer_cannot_list_users_or_assignees(client, auth_headers):
    headers = auth_headers("customer1")
    assert client.get("/api/users", headers=headers).status_code == 403
    assert client.get("/api/users/assignees", headers=headers).status_code == 403


def test_agent_cannot_manage_users_or_categories(client, auth_headers, users, categories):
    headers = auth_headers("agent1")
    assert client.get("/api/users", headers=headers).status_code == 403
    assert (
        client.patch(
            f"/api/users/{users['customer1'].id}", json={"role": "agent"}, headers=headers
        ).status_code
        == 403
    )
    assert (
        client.post("/api/categories", json={"name": "Printers"}, headers=headers).status_code
        == 403
    )
    category_id = categories["Hardware"].id
    assert client.delete(f"/api/categories/{category_id}", headers=headers).status_code == 403


def test_only_admin_can_delete_ticket(client, auth_headers, make_ticket):
    ticket = make_ticket("customer1")
    url = f"/api/tickets/{ticket['id']}"
    assert client.delete(url, headers=auth_headers("customer1")).status_code == 403
    assert client.delete(url, headers=auth_headers("agent1")).status_code == 403
    assert client.delete(url, headers=auth_headers("admin")).status_code == 204


def test_deactivated_user_token_is_rejected(client, auth_headers, users):
    customer_headers = auth_headers("customer1")
    assert client.get("/api/auth/me", headers=customer_headers).status_code == 200
    response = client.patch(
        f"/api/users/{users['customer1'].id}",
        json={"is_active": False},
        headers=auth_headers("admin"),
    )
    assert response.status_code == 200
    assert client.get("/api/auth/me", headers=customer_headers).status_code == 401


def test_test_reset_endpoint_absent_when_e2e_disabled(client):
    assert client.post("/api/test/reset").status_code == 404
