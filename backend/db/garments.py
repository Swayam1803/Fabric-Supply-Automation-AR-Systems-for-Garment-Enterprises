from pymongo.database import Database

# anchors are (left shoulder, right shoulder, hip midpoint) pixel positions
# within that garment's own image, in backend/tryon/assets/ -- see
# backend/tryon/overlay.py's warp_garment(). First 3 are Pexels-licensed
# mockup photos ("Mr. Mockup", "mockupbee", "Hanna Pad"). The other 10 are
# H&M product photos the user bought/saved for this project, cut out with
# the same GrabCut + largest-component + hole-fill pipeline; 4 of them
# (Ramones/Iron Maiden x2/Nas) carry third-party band/artist graphics --
# included for this non-commercial academic demo at the user's explicit
# call after a trademark-exposure flag (see docs/phase-logs/phase7-plan.md's
# 2026-10-08 addendum).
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
    {
        "name": "Ramones Tee",
        "image_path": "ramones_tee.png",
        "anchors": [[145.3, 133.3], [721.7, 133.3], [433.5, 803.0]],
    },
    {
        "name": "Peak Season Tee",
        "image_path": "peak_season_tee.png",
        "anchors": [[150.8, 131.9], [750.2, 131.9], [450.5, 794.0]],
    },
    {
        "name": "Sports Archive Tee",
        "image_path": "sports_archive_tee.png",
        "anchors": [[150.8, 129.9], [750.2, 129.9], [450.5, 781.4]],
    },
    {
        "name": "Iron Maiden Tee",
        "image_path": "iron_maiden_tee.png",
        "anchors": [[143.2, 133.3], [710.8, 133.3], [427.0, 803.0]],
    },
    {
        "name": "Nas Tee",
        "image_path": "nas_tee.png",
        "anchors": [[141.4, 133.3], [701.6, 133.3], [421.5, 803.0]],
    },
    {
        "name": "East Pilot Club Tee",
        "image_path": "east_pilot_tee.png",
        "anchors": [[148.2, 133.3], [736.8, 133.3], [442.5, 803.0]],
    },
    {
        "name": "Iron Maiden Polo",
        "image_path": "iron_maiden_polo.png",
        "anchors": [[150.8, 125.4], [750.2, 125.4], [450.5, 752.7]],
    },
    {
        "name": "RS Graphic Tee",
        "image_path": "rs_graphic_tee.png",
        "anchors": [[145.9, 133.3], [725.1, 133.3], [435.5, 803.0]],
    },
    {
        "name": "Taupe Knit Polo",
        "image_path": "taupe_knit_polo.png",
        "anchors": [[132.7, 132.5], [660.3, 132.5], [396.5, 802.9]],
    },
    {
        "name": "Varsity Rugby Polo",
        "image_path": "varsity_rugby_polo.png",
        "anchors": [[143.5, 133.3], [712.5, 133.3], [428.0, 803.0]],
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
