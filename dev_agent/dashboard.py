import os
import time
import requests
import streamlit as st

st.set_page_config(page_title="Cloud Incident Agent", layout="wide")

st.title("🚨 Cloud Incident Remediation Center (Gemini 3.5)")
st.caption("Taskmaster Track | Google GenAI SDK | Cloud Run")

# Get live Cloud Run backend URL from environment or fall back to your deployed backend URL
DEFAULT_BACKEND_URL = os.getenv(
    "BACKEND_URL", "https://devops-agent-1071044690621.asia-south1.run.app/"
)
DEFAULT_WEBHOOK = f"{DEFAULT_BACKEND_URL.rstrip('/')}/webhook/incident"

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Trigger Outage Scenario")
    webhook_url = st.text_input("Cloud Run Webhook Target", DEFAULT_WEBHOOK)
    alert_id = st.text_input("Alert ID", "ALT-9042")
    service_name = st.selectbox("Target Service", ["auth-service", "cache-redis-01", "payment-api"])
    
    log_scenario = st.radio("Incident Scenario", [
        "Redis Memory Overflow (Multimodal + Cache Clear)",
        "Database Connection Exhaustion (Human Approval + Service Restart)"
    ])

    default_logs = {
        "Redis Memory Overflow (Multimodal + Cache Clear)": "FATAL 2026-08-28 11:35:00 [cache-redis-01] Redis memory limit reached (99.8% capacity). OutOfMemoryError.",
        "Database Connection Exhaustion (Human Approval + Service Restart)": "CRITICAL 2026-08-28 11:36:12 [auth-service] ConnectionPoolExhaustedException: 100/100 connections in use. Requests timing out."
    }

    log_text = st.text_area("System Logs", default_logs[log_scenario], height=120)
    uploaded_file = st.file_uploader("Upload Grafana Metric Screenshot (Optional)", type=["png", "jpg"])

    trigger_btn = st.button("🚨 Simulate Incident", type="primary")

with col2:
    st.subheader("2. Real-Time Agent Execution Log")
    terminal_placeholder = st.empty()

if trigger_btn:
    st.write("DEBUG: Button clicked")

    logs_stream = []

    def ui_logger(msg: str):
        logs_stream.append(f"[{time.strftime('%H:%M:%S')}] {msg}")
        terminal_placeholder.code(
            "\n".join(logs_stream),
            language="text"
        )

    ui_logger("⚡ Button clicked successfully")

    ui_logger(f"🔗 Webhook URL: {webhook_url}")

    files = {}

    if uploaded_file:
        ui_logger(f"📎 Uploading file: {uploaded_file.name}")
        files["metrics_image"] = (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type
        )

    data = {
        "alert_id": alert_id,
        "service": service_name,
        "log_data": log_text
    }

    ui_logger("📦 Payload prepared")
    ui_logger("⚡ Sending POST request...")

    try:
        res = requests.post(
            webhook_url,
            data=data,
            files=files,
            timeout=60
        )

        ui_logger(f"📡 HTTP Status: {res.status_code}")

        if res.status_code == 200:
            ui_logger("✅ Webhook HTTP 200 OK.")

            try:
                response_json = res.json()
                ui_logger(
                    f"📩 Server Response: "
                    f"{response_json.get('message', 'Dispatched')}"
                )
                st.success("🎉 Incident Dispatched!")
                st.json(response_json)

            except Exception:
                ui_logger(f"📩 Server Response: {res.text}")

        else:
            ui_logger(f"❌ Error HTTP {res.status_code}")
            ui_logger(f"❌ Response: {res.text}")

    except requests.exceptions.Timeout:
        ui_logger("❌ Request timed out after 60 seconds")

    except requests.exceptions.RequestException as e:
        ui_logger(f"❌ Request failed: {str(e)}")

    except Exception as e:
        ui_logger(f"❌ Unexpected error: {str(e)}")
