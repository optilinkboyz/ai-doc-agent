def test_register_and_list_repository(client):
    response = client.post("/repos", json={"full_name": "octocat/hello-world"})
    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "octocat/hello-world"
    assert body["default_branch"] == "main"

    duplicate = client.post("/repos", json={"full_name": "octocat/hello-world"})
    assert duplicate.status_code == 409

    listing = client.get("/repos")
    assert listing.status_code == 200
    assert len(listing.json()) == 1


def test_get_missing_repository_404(client):
    response = client.get("/repos/999")
    assert response.status_code == 404
