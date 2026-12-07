def test_any_user_lists_categories(client, auth_headers, categories):
    response = client.get("/api/categories", headers=auth_headers("customer1"))
    assert response.status_code == 200
    assert [c["name"] for c in response.json()] == ["Hardware", "Software"]


def test_admin_creates_category(client, auth_headers):
    response = client.post(
        "/api/categories",
        json={"name": " Printers ", "description": "Printing issues"},
        headers=auth_headers("admin"),
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Printers"
    assert response.json()["description"] == "Printing issues"


def test_duplicate_category_returns_409(client, auth_headers, categories):
    response = client.post(
        "/api/categories", json={"name": "hardware"}, headers=auth_headers("admin")
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Category name already exists"


def test_admin_updates_category(client, auth_headers, categories):
    url = f"/api/categories/{categories['Hardware'].id}"
    response = client.patch(
        url,
        json={"name": "Devices", "description": "Hardware and devices"},
        headers=auth_headers("admin"),
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Devices"
    missing = client.patch(
        "/api/categories/9999", json={"name": "Nope"}, headers=auth_headers("admin")
    )
    assert missing.status_code == 404


def test_delete_unused_category(client, auth_headers, categories):
    url = f"/api/categories/{categories['Software'].id}"
    assert client.delete(url, headers=auth_headers("admin")).status_code == 204
    names = [c["name"] for c in client.get("/api/categories", headers=auth_headers("admin")).json()]
    assert names == ["Hardware"]


def test_delete_category_in_use_returns_409(client, auth_headers, make_ticket, categories):
    make_ticket("customer1")
    make_ticket("customer1")
    url = f"/api/categories/{categories['Hardware'].id}"
    response = client.delete(url, headers=auth_headers("admin"))
    assert response.status_code == 409
    assert response.json()["detail"] == "Category is used by 2 tickets"
