from fastapi import APIRouter, UploadFile

from backend.fabric_ml.classifier import classify_fabric

router = APIRouter()


@router.post("/classify-fabric")
async def classify_fabric_endpoint(file: UploadFile) -> dict:
    image_bytes = await file.read()
    return classify_fabric(image_bytes)
