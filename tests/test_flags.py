def test_create_flag_requires_login(client):
    response = client.post("/flags",json = {"name":"new_checkout"})
    assert response.status_code == 401

def test_create_flag(client,auth_headers):
    response = client.post("/flags",json={"name":"new_checkout"},headers = auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "new_checkout"
    assert data["enabled"] == False
    assert data["rollout_percent"] == 0

def test_create_duplicate_flag(client,auth_headers):
    first = client.post("/flags",json={"name":"new_checkout"},headers = auth_headers)
    second = client.post("/flags",json={"name":"new_checkout"},headers = auth_headers)
    assert first.status_code == 201
    assert second.status_code == 400

def test_list_flags(client,auth_headers):
    response = client.post("/flags",json={"name":"new_checkout"},headers = auth_headers)
    assert response.status_code == 201
    result = client.get("/flags",headers = auth_headers)
    assert result.status_code == 200
    assert len(result.json()) == 1

def test_get_missing_flag(client, auth_headers):
    response = client.get("/flags/999", headers=auth_headers)
    assert response.status_code == 404


def test_patch_only_changes_sent_fields(client, auth_headers):
    created = client.post("/flags", json={"name": "new_checkout"}, headers=auth_headers)
    flag_id = created.json()["id"]

    response = client.patch(f"/flags/{flag_id}", json={"enabled": True}, headers=auth_headers)
    data = response.json()
    assert response.status_code == 200
    assert data["enabled"] == True
    assert data["rollout_percent"] == 0
    assert data["name"] == "new_checkout"


def test_patch_invalid_percent(client, auth_headers):
    created = client.post("/flags", json={"name": "new_checkout"}, headers=auth_headers)
    flag_id = created.json()["id"]

    response = client.patch(f"/flags/{flag_id}", json={"rollout_percent": 150}, headers=auth_headers)
    assert response.status_code == 422


def test_delete_flag(client, auth_headers):
    created = client.post("/flags", json={"name": "new_checkout"}, headers=auth_headers)
    flag_id = created.json()["id"]

    deleted = client.delete(f"/flags/{flag_id}", headers=auth_headers)
    assert deleted.status_code == 204

    fetched = client.get(f"/flags/{flag_id}", headers=auth_headers)
    assert fetched.status_code == 404