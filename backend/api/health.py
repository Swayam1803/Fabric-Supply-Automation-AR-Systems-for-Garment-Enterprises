from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/measure")
def measure() -> dict:
    """Stub — real pose-based measurement lands in a later phase."""
    return {"status": "stub", "detail": "measurement pipeline not implemented yet"}
