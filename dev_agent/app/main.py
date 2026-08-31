from typing import Optional
from fastapi import FastAPI, BackgroundTasks, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent import MODEL_NAME, run_remediation_agent

app = FastAPI(title="Autonomous Cloud Incident Agent")

# Enable CORS for cross-origin requests from Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows calls from your deployed Streamlit frontend
    allow_credentials=True,
    allow_methods=["*"],  # Allows GET, POST, OPTIONS, etc.
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "ACTIVE",
        "model": MODEL_NAME,  # Returns the exact model string configured in agent.py
        "engine": "Google GenAI SDK"
    }

@app.post("/webhook/incident")
async def handle_incident(
    background_tasks: BackgroundTasks,
    alert_id: str = Form(...),
    service: str = Form(...),
    log_data: str = Form(...),
    metrics_image: Optional[UploadFile] = File(None)
):
    image_bytes = None
    if metrics_image:
        image_bytes = await metrics_image.read()

    # Background asynchronous task execution
    background_tasks.add_task(
        run_remediation_agent,
        system_log=log_data,
        alert_id=alert_id,
        image_bytes=image_bytes
    )
    
    return {
        "status": "ACKNOWLEDGED",
        "alert_id": alert_id,
        "mode": "ASYNCHRONOUS_BACKGROUND_WORKER",
        "message": "Gemini Agent dispatched to resolve incident."
    }