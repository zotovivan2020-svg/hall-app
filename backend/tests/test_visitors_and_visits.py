def visit_payload(visitor_id):
    return {
        "visit_date": "2026-07-18",
        "entry_time": "10:00:00",
        "exit_time": "11:30:00",
        "hall": "Зал живописи",
        "visitor_id": visitor_id,
    }


def test_visitor_crud_and_search(client, auth_headers):
    created = client.post(
        "/api/visitors",
        json={
            "full_name": "Анна Петрова",
            "phone": "+71111111111",
            "is_discount": True,
        },
        headers=auth_headers,
    )
    assert created.status_code == 201
    visitor_id = created.json()["id"]

    assert len(client.get("/api/visitors", params={"search": "Анна"}).json()) == 1
    assert len(client.get("/api/visitors", params={"search": "+7111"}).json()) == 1
    assert client.get(f"/api/visitors/{visitor_id}").status_code == 200

    updated = client.put(
        f"/api/visitors/{visitor_id}",
        json={
            "full_name": "Анна Сидорова",
            "phone": None,
            "is_discount": False,
        },
        headers=auth_headers,
    )
    assert updated.json()["full_name"] == "Анна Сидорова"

    assert client.delete(
        f"/api/visitors/{visitor_id}",
        headers=auth_headers,
    ).status_code == 204
    assert client.get(f"/api/visitors/{visitor_id}").status_code == 404


def test_missing_visitor_operations(client, auth_headers):
    payload = {"full_name": "Посетитель", "phone": None, "is_discount": False}
    assert client.get("/api/visitors/999").status_code == 404
    assert client.put(
        "/api/visitors/999",
        json=payload,
        headers=auth_headers,
    ).status_code == 404
    assert client.delete("/api/visitors/999", headers=auth_headers).status_code == 404


def test_visit_crud_search_and_report(client, auth_headers, visitor):
    created = client.post(
        "/api/visits",
        json=visit_payload(visitor["id"]),
        headers=auth_headers,
    )
    assert created.status_code == 201
    visit_id = created.json()["id"]
    assert created.json()["visitor"]["full_name"] == "Иван Иванов"

    assert len(client.get("/api/visits", params={"search": "Иван"}).json()) == 1
    assert len(client.get("/api/visits", params={"search": "живописи"}).json()) == 1
    assert client.get(f"/api/visits/{visit_id}").status_code == 200

    payload = visit_payload(visitor["id"])
    payload["hall"] = "Восточный зал"
    updated = client.put(
        f"/api/visits/{visit_id}",
        json=payload,
        headers=auth_headers,
    )
    assert updated.json()["hall"] == "Восточный зал"

    report = client.get("/api/reports/visits-by-hall")
    assert report.json() == [{"hall": "Восточный зал", "visits_count": 1}]
    assert client.get("/api/reports/visits-by-hall").json() == report.json()

    assert client.delete(f"/api/visits/{visit_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/visits/{visit_id}").status_code == 404


def test_visit_rejects_missing_visitor(client, auth_headers, visitor):
    payload = visit_payload(999)
    assert client.post(
        "/api/visits",
        json=payload,
        headers=auth_headers,
    ).status_code == 404

    created = client.post(
        "/api/visits",
        json=visit_payload(visitor["id"]),
        headers=auth_headers,
    ).json()
    assert client.put(
        f"/api/visits/{created['id']}",
        json=payload,
        headers=auth_headers,
    ).status_code == 404


def test_missing_visit_operations(client, auth_headers, visitor):
    assert client.get("/api/visits/999").status_code == 404
    assert client.put(
        "/api/visits/999",
        json=visit_payload(visitor["id"]),
        headers=auth_headers,
    ).status_code == 404
    assert client.delete("/api/visits/999", headers=auth_headers).status_code == 404
