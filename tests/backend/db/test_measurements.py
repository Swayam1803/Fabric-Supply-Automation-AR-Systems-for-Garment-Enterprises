from backend.db.measurements import get_measurements, save_measurement


def test_saved_measurement_is_retrievable_for_that_user(fake_db):
    save_measurement(fake_db, "user-1", {"chest_cm": 100.0})

    results = get_measurements(fake_db, "user-1")

    assert len(results) == 1
    assert results[0]["chest_cm"] == 100.0
    assert results[0]["user_id"] == "user-1"


def test_measurements_are_scoped_per_user(fake_db):
    save_measurement(fake_db, "user-1", {"chest_cm": 100.0})
    save_measurement(fake_db, "user-2", {"chest_cm": 90.0})

    assert len(get_measurements(fake_db, "user-1")) == 1
    assert len(get_measurements(fake_db, "user-2")) == 1
