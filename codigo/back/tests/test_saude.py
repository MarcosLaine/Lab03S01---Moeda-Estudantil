def test_saude_responde_sem_login(client):
    resp = client.get("/api/saude")

    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}
