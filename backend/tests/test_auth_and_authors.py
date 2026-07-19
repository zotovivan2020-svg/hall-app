def test_health_and_swagger(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200


def test_login_success_and_failure(client):
    good = client.post(
        "/api/auth/token",
        data={"username": "admin", "password": "admin"},
    )
    assert good.status_code == 200
    assert good.json()["token_type"] == "bearer"

    bad = client.post(
        "/api/auth/token",
        data={"username": "admin", "password": "wrong"},
    )
    assert bad.status_code == 401


def test_protected_endpoint_requires_token(client):
    response = client.post(
        "/api/authors",
        json={"full_name": "Автор", "country": None, "birth_year": None},
    )
    assert response.status_code == 401


def test_invalid_token_is_rejected(client):
    response = client.post(
        "/api/authors",
        json={"full_name": "Автор", "country": None, "birth_year": None},
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


def test_author_crud_and_search(client, auth_headers):
    created = client.post(
        "/api/authors",
        json={"full_name": "Клод Моне", "country": "Франция", "birth_year": 1840},
        headers=auth_headers,
    )
    assert created.status_code == 201
    author_id = created.json()["id"]

    listed = client.get("/api/authors", params={"search": "Фран"})
    assert [item["id"] for item in listed.json()] == [author_id]

    received = client.get(f"/api/authors/{author_id}")
    assert received.json()["full_name"] == "Клод Моне"

    updated = client.put(
        f"/api/authors/{author_id}",
        json={"full_name": "Оскар-Клод Моне", "country": "Франция", "birth_year": 1840},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["full_name"] == "Оскар-Клод Моне"

    deleted = client.delete(f"/api/authors/{author_id}", headers=auth_headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/authors/{author_id}").status_code == 404


def test_author_validation_and_missing(client, auth_headers):
    invalid = client.post(
        "/api/authors",
        json={"full_name": "A", "country": "Россия", "birth_year": 3000},
        headers=auth_headers,
    )
    assert invalid.status_code == 422
    assert client.put(
        "/api/authors/999",
        json={"full_name": "Автор", "country": None, "birth_year": None},
        headers=auth_headers,
    ).status_code == 404
    assert client.delete("/api/authors/999", headers=auth_headers).status_code == 404
