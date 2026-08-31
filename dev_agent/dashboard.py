import streamlit as st
import requests
import time

st.set_page_config(page_title="Cloud Incident Agent", layout="wide")

st.title("🚨 Cloud Incident Remediation Center (Gemini 3.5)")
st.caption("Taskmaster Track | Google GenAI SDK | Cloud Run")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Trigger Outage Scenario")
    webhook_url = st.text_input("Cloud Run Webhook Target", "http://localhost:8080/webhook/incident")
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
    logs_stream = []
    
    def ui_logger(msg: str):
        logs_stream.append(f"[{time.strftime('%H:%M:%S')}] {msg}")
        terminal_placeholder.code("\n".join(logs_stream), language="bash")

    ui_logger("⚡ Sending payload to agent endpoint...")
    
    files = {}
    if uploaded_file:
        files["metrics_image"] = (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)

    data = {
        "alert_id": alert_id,
        "service": service_name,
        "log_data": log_text
    }

    try:
        res = requests.post(webhook_url, data=data, files=files)
        if res.status_code == 200:
            ui_logger("✅ Webhook HTTP 200 OK. Agent executing in background...")
            # Import local agent for visual UI streaming display
            from app.agent import run_remediation_agent
            img_data = uploaded_file.getvalue() if uploaded_file else None
            run_remediation_agent(log_text, alert_id, img_data, logger_callback=ui_logger)
            st.success("🎉 Incident Fully Resolved & Post-Mortem Committed!")
        else:
            ui_logger(f"❌ Error: {res.text}")
    except Exception as e:
        ui_logger(f"❌ Connection Failed: {str(e)}")