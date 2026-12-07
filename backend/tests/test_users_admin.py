def test_admin_lists_users(client, auth_headers):
    headers = auth_headers("admin")
    everyone = client.get("/api/users", headers=headers).json()
    assert len(everyone) == 6
    assert [u["id"] for u in everyone] == sorted(u["id"] for u in everyone)

    agents = client.get("/api/users?role=agent", headers=headers).json()
    assert {u["email"] for u in agents} == {"agent1@test.io", "agent2@test.io"}

    matches = client.get("/api/users?q=CUSTOMER2", headers=headers).json()
    assert [u["email"] for u in matches] == ["customer2@test.io"]


def test_admin_changes_role(client, auth_headers, users):
    response = client.patch(
        f"/api/users/{users['customer1'].id}", json={"role": "agent"}, headers=auth_headers("admin")
    )
    assert response.status_code == 200
    assert response.json()["role"] == "agent"


def test_admin_deactivates_and_reactivates_user(client, auth_headers, users):
    url = f"/api/users/{users['customer1'].id}"
    credentials = {"email": "customer1@test.io", "password": "Password@123"}
    admin = auth_headers("admin")

    client.patch(url, json={"is_active": False}, headers=admin)
    assert client.post("/api/auth/login", json=credentials).status_code == 403

    client.patch(url, json={"is_active": True}, headers=admin)
    assert client.post("/api/auth/login", json=credentials).status_code == 200


def test_admin_cannot_change_own_role_or_status(client, auth_headers, users):
    response = client.patch(
        f"/api/users/{users['admin'].id}", json={"role": "customer"}, headers=auth_headers("admin")
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "You cannot change your own role or active status"


def test_update_missing_user_returns_404(client, auth_headers):
    response = client.patch(
        "/api/users/9999", json={"role": "agent"}, headers=auth_headers("admin")
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_assignees_lists_active_staff_only(client, auth_headers):
    response = client.get("/api/users/assignees", headers=auth_headers("agent1"))
    assert response.status_code == 200
    assert [u["full_name"] for u in response.json()] == ["Admin User", "Agent One", "Agent Two"]
