def create_flag(client, auth_headers, enabled, rollout_percent):
    response = client.post(
        "/flags",
        json={"name": "new_checkout", "enabled": enabled, "rollout_percent": rollout_percent},
        headers=auth_headers,
    )
    return response.json()["id"]


def evaluate(client, user_id):
    response = client.get("/evaluate", params={"flag": "new_checkout", "user_id": user_id})
    return response.json()["enabled"]


def test_evaluate_unknown_flag(client):
    response = client.get("/evaluate", params={"flag": "nope", "user_id": "1"})
    assert response.status_code == 404


def test_evaluate_flag_off(client, auth_headers):
    create_flag(client, auth_headers, False, 100)
    for i in range(1, 21):
        assert evaluate(client, str(i)) == False


def test_evaluate_100_percent(client, auth_headers):
    create_flag(client, auth_headers, True, 100)
    for i in range(1, 21):
        assert evaluate(client, str(i)) == True


def test_evaluate_0_percent(client, auth_headers):
    create_flag(client, auth_headers, True, 0)
    for i in range(1, 21):
        assert evaluate(client, str(i)) == False


def test_evaluate_is_stable(client, auth_headers):
    create_flag(client, auth_headers, True, 50)
    for i in range(1, 21):
        first = evaluate(client, str(i))
        second = evaluate(client, str(i))
        assert first == second


def test_rollout_only_grows(client, auth_headers):
    flag_id = create_flag(client, auth_headers, True, 50)

    users_in = []
    for i in range(1, 101):
        if evaluate(client, str(i)):
            users_in.append(str(i))
    assert len(users_in) > 0

    client.patch(f"/flags/{flag_id}", json={"rollout_percent": 80}, headers=auth_headers)

    for user in users_in:
        assert evaluate(client, user) == True  