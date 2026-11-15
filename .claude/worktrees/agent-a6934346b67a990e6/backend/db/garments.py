from pymongo.database import Database

# anchors are (left shoulder, right shoulder, hip midpoint) pixel positions
# within that garment's own image, in backend/tryon/assets/ -- see
# backend/tryon/overlay.py's warp_garment(). Real garment photos (Pexels
# License, free for commercial/non-commercial use, no attribution required
# -- "Mr. Mockup", "mockupbee", and "Hanna Pad"), not renders.
_SEED_GARMENTS = [
    {
        "name": "Classic Tee",
        "image_path": "classic_tee.png",
        "anchors": [[254.3, 136.0], [612.7, 136.0], [433.5, 483.3]],
    },
    {
        "name": "Relaxed Tee",
        "image_path": "relaxed_tee.png",
        "anchors": [[284.7, 138.8], [619.3, 138.8], [452.0, 490.7]],
    },
    {
        "name": "Black Tee",
        "image_path": "black_tee.png",
        "anchors": [[290.5, 95.4], [628.5, 95.4], [459.5, 450.3]],
    },
]


def seed_garment_catalog(db: Database) -> None:
    """Keeps garment_catalog in sync with _SEED_GARMENTS: upserts each entry
    by name, and removes any catalog document whose name is no longer in
    the list (e.g. a retired placeholder), so an already-seeded cluster
    doesn't accumulate stale entries every time this list changes.
    """
    seed_names = {garment["name"] for garment in _SEED_GARMENTS}
    for garment in _SEED_GARMENTS:
        db.garment_catalog.update_one({"name": garment["name"]}, {"$set": garment}, upsert=True)
    for doc in list(db.garment_catalog.find({})):
        if doc["name"] not in seed_names:
            db.garment_catalog.delete_one({"_id": doc["_id"]})


def list_garments(db: Database) -> list[dict]:
    docs = db.garment_catalog.find()
    return [{**doc, "_id": str(doc["_id"])} for doc in docs]
