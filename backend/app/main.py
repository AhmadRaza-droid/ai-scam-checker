from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from .models import MessageRequest, ScamResponse
from .scam_detector import detect_scam
from .ocr_processor import extract_text_from_image

app = FastAPI(title="AI Scam Checker", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "AI Scam Checker API is running!"}

@app.post("/detect/text", response_model=ScamResponse)
async def detect_text(request: MessageRequest):
    if not request.text or len(request.text.strip()) < 3:
        raise HTTPException(status_code=400, detail="Text is too short")
    result = detect_scam(request.text)
    return result

@app.post("/detect/image", response_model=ScamResponse)
async def detect_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    image_bytes = await file.read()
    extracted_text = extract_text_from_image(image_bytes)
    if not extracted_text:
        raise HTTPException(status_code=400, detail="Could not extract text from image")
    result = detect_scam(extracted_text)
    return result

@app.get("/health")
async def health_check():
    return {"status": "healthy"}