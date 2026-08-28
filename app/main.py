from fastapi import FastAPI
from dotenv import load_dotenv
from app.routes.analyse import router as analyse_router

load_dotenv()

app = FastAPI(
    title="Netra Vision API",
    description="AI powered crop disease detection using gemini vision. upload",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {
        "app":"netra-vision",
        "version":"1.0.0",
        "description":"AI powered crop disease detection using gemini vision. upload",
        "endpoints":{
            "POST /analyse":"Upload an image for desease detection",
            "POST /ananlyse/batch ":"Upload multiple image for desease detection",
            "GET /analyses" : "Retrieve a list of all analyses performed",
            "GET /analyses/{analysis_id}" : "Retrieve details of a specific analysis by ID"
        }

    }
app.include_router(analyse_router)