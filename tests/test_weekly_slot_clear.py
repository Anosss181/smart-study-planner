from database.operations import get_weekly_availability


def test_clear_all_weekly_slots(authenticated_client, user_id):
    client = authenticated_client
    response = client.post("/weekly-availability/add", data={
        "day": ["Monday", "Monday"],
        "start_time": ["09:00", "13:00"],
        "end_time": ["11:00", "15:00"],
    })
    assert response.status_code == 200
    assert len(get_weekly_availability(user_id=user_id)) == 2
    assert client.post("/weekly-availability/add", data={"clear": "1"}).status_code == 200
    assert get_weekly_availability(user_id=user_id) == []
