from app.services.image import save_image
import uuid
from app.services.image import resize_image_if_needed
from app.services.image import validate_image
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.vision import analyse_image as vision_analyse_image

router = APIRouter(
    prefix= "/analyse",
    tags=["Analyse"]
)

async def process_single_image(file: UploadFile):
    """
    Process a single image for disease detection
    """
    content = await file.read()
    validation = validate_image(content, file.content_type)

    if not validation["is_valid"]:
        raise HTTPException(status_code=400, detail = validation["message"])
    
    processed = resize_image_if_needed(content)

    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_image(processed, "uploads", unique_name)
    try:
        result = await vision_analyse_image(processed, file.content_type)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI Vision service error: {str(e)}")
    
    print(f"Analysis result for {file.filename} : {result}")
    return result


@router.post("/")
async def analyse_image(file: UploadFile = File(...)):
    """
    Endpoint to upload an image for disease detection.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type, Please upload an image.")
    
    result = await process_single_image(file)

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "data": result
    }