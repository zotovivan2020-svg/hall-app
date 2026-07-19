def exhibit_payload(author_id):
    return {
        "title": "Девятый вал",
        "creation_year": 1850,
        "category": "Картина",
        "hall": "Главный зал",
        "author_id": author_id,
    }


def test_exhibit_crud_search_and_report(client, auth_headers, author):
    created = client.post(
        "/api/exhibits",
        json=exhibit_payload(author["id"]),
        headers=auth_headers,
    )
    assert created.status_code == 201
    exhibit_id = created.json()["id"]
    assert created.json()["author"]["full_name"] == "Илья Репин"

    assert len(client.get("/api/exhibits", params={"search": "Девятый"}).json()) == 1
    assert len(client.get("/api/exhibits", params={"search": "Репин"}).json()) == 1
    assert client.get(f"/api/exhibits/{exhibit_id}").status_code == 200

    payload = exhibit_payload(author["id"])
    payload["hall"] = "Зал живописи"
    updated = client.put(
        f"/api/exhibits/{exhibit_id}",
        json=payload,
        headers=auth_headers,
    )
    assert updated.json()["hall"] == "Зал живописи"

    report = client.get("/api/reports/exhibits-by-category")
    assert report.json() == [{"category": "Картина", "exhibits_count": 1}]
    assert client.get("/api/reports/exhibits-by-category").json() == report.json()

    assert client.delete(
        f"/api/exhibits/{exhibit_id}",
        headers=auth_headers,
    ).status_code == 204
    assert client.get(f"/api/exhibits/{exhibit_id}").status_code == 404


def test_exhibit_rejects_missing_author(client, auth_headers, author):
    payload = exhibit_payload(999)
    assert client.post(
        "/api/exhibits",
        json=payload,
        headers=auth_headers,
    ).status_code == 404

    created = client.post(
        "/api/exhibits",
        json=exhibit_payload(author["id"]),
        headers=auth_headers,
    ).json()
    payload["title"] = "Изменённый экспонат"
    assert client.put(
        f"/api/exhibits/{created['id']}",
        json=payload,
        headers=auth_headers,
    ).status_code == 404


def test_missing_exhibit_operations(client, auth_headers, author):
    assert client.get("/api/exhibits/999").status_code == 404
    assert client.put(
        "/api/exhibits/999",
        json=exhibit_payload(author["id"]),
        headers=auth_headers,
    ).status_code == 404
    assert client.delete("/api/exhibits/999", headers=auth_headers).status_code == 404
