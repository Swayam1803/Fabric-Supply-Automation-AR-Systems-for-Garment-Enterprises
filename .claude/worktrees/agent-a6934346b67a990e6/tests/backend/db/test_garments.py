from backend.db.garments import list_garments, seed_garment_catalog


def test_seed_populates_catalog_once(fake_db):
    seed_garment_catalog(fake_db)
    seed_garment_catalog(fake_db)

    names = {g["name"] for g in list_garments(fake_db)}
    assert names == {"Classic Tee", "Relaxed Tee", "Black Tee"}
    assert len(list_garments(fake_db)) == 3


def test_seed_reaches_an_already_seeded_catalog(fake_db):
    fake_db.garment_catalog.insert_one({"name": "Classic Tee", "image_path": "old/stale/path.png"})

    seed_garment_catalog(fake_db)

    garments = {g["name"]: g["image_path"] for g in list_garments(fake_db)}
    assert garments["Classic Tee"] == "classic_tee.png"
    assert len(garments) == 3


def test_seed_prunes_retired_garments(fake_db):
    fake_db.garment_catalog.insert_one({"name": "Placeholder Shirt", "model_path": "assets/garments/shirt_placeholder.glb"})

    seed_garment_catalog(fake_db)

    names = {g["name"] for g in list_garments(fake_db)}
    assert "Placeholder Shirt" not in names
    assert names == {"Classic Tee", "Relaxed Tee", "Black Tee"}
