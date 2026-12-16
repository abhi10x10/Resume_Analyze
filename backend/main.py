from fastapi import FastAPI
from fastapi import FastAPI, UploadFile, File
from backend.config import UPLOAD_DIR
from fastapi import HTTPException
from backend.pdf_reader import extract_text
from backend.llm import analyze
from fastapi.middleware.cors import CORSMiddleware
import shutil
app = FastAPI()
@app.middleware("http")
async def catch_exceptions_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal Server Error"}
        )
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://resume-analyze-fw002.vercel.app",  # Your Vercel frontend domain (exactly as shown in the error)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def home():
    return {
        "message": "Welcome to Resume Analyzer"
    }

@app.post("/upload")
async def upload_resume(resume: UploadFile = File(...)):
    if resume.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )
    file_path = UPLOAD_DIR / resume.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)

    try:
        text = extract_text(file_path)
        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="The uploaded PDF is empty or contains no readable text."
            )
        if len(text.strip()) < 30:
            raise HTTPException(
                status_code=400,
                detail="Resume text is too short. Please upload a valid resume."
            )
        analysis = analyze(text)

        return {
        "filename": resume.filename,
        "analysis": analysis
        }

    except Exception as e:
        print(e)
        raise
    