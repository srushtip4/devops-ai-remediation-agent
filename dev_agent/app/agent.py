import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.tools.cloud_actions import restart_service, clear_cache_pool
from app.tools.github_tool import create_github_incident, commit_post_mortem
from app.tools.slack_tool import send_approval_request, notify_slack

# Load environment variables
load_dotenv()
MODEL_NAME = "gemini-3.5-flash"
PROJECT_ID = os.environ.get("GCP_PROJECT_ID")
LOCATION = os.environ.get("GCP_LOCATION")

if not PROJECT_ID:
    raise ValueError("GCP_PROJECT_ID is missing from your .env file!")

# Initialize using ADC via Vertex AI mode (No API key needed)
client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location=LOCATION
)

remediation_tools = [
    restart_service,
    clear_cache_pool,
    create_github_incident,
    commit_post_mortem,
    send_approval_request,
    notify_slack
]

def run_remediation_agent(system_log: str, alert_id: str, image_bytes: bytes = None, logger_callback=None):
    """
    Executes Gemini 3.5 Incident Agent with Multimodal inputs, Function Calling,
    and Post-Mortem Generation.
    """
    def log(msg: str):
        if logger_callback:
            logger_callback(msg)
        print(msg)

    log(f"🤖 [Agent Core] Initializing Gemini 3.5 for Incident `{alert_id}`...")

    prompt = f"""
    You are an Autonomous Cloud Infrastructure Incident Agent.
    Incident ID: {alert_id}
    
    Task Instructions:
    1. Analyze the text logs (and optional system metric graph image attached).
    2. Identify the root cause.
    3. If the fix requires restarting services or clearing memory, request Human Approval via Slack FIRST or execute appropriate tool.
    4. Execute remediation tools once appropriate.
    5. Log a GitHub Issue summarizing the active outage.
    6. Generate a full, professional Markdown Post-Mortem (RCA) and commit it to GitHub.
    7. Post a final success summary to Slack.

    SYSTEM LOGS:
    {system_log}
    """

    contents = []
    if image_bytes:
        log("📊 [Agent Core] Attaching dashboard screenshot for Multimodal Gemini Analysis...")
        contents.append(types.Part.from_bytes(data=image_bytes, mime_type="image/png"))
    
    contents.append(prompt)

    log("🧠 [Agent Core] Evaluating log patterns and selecting tool execution path...")

    # Execute Gemini 3.5 with Tool Calling
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            tools=remediation_tools,
            temperature=0.1
        )
    )

    log("✅ [Agent Core] Incident analysis and execution sequence complete.")
    return response.text

print(f"DEBUG PROJECT: {PROJECT_ID}")
print(f"DEBUG LOCATION: {LOCATION}")
print(f"DEBUG MODEL: {MODEL_NAME}")