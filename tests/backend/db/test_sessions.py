from backend.db.sessions import save_fitting_session


def test_saved_session_is_recorded(fake_db):
    save_fitting_session(fake_db, "user-1", "garment-1")

    docs = fake_db.fitting_sessions.find({"user_id": "user-1"})
    assert len(docs) == 1
    assert docs[0]["garment_id"] == "garment-1"
