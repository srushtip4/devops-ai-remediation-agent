import os
import requests

def send_approval_request(incident_id: str, proposed_action: str, reason: str) -> str:
    """Posts an interactive Human-in-the-Loop approval card to Slack before running dangerous actions."""
    url = os.environ.get("SLACK_WEBHOOK_URL")
    if not url:
        return f"MOCK SLACK APPROVAL GATE: Requesting permission to run '{proposed_action}'"

    payload = {
        "text": f"⚠️ *ACTION REQUIRED: Incident {incident_id}*",
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"🚨 *High-Impact Action Requested*\n*Incident:* `{incident_id}`\n*Proposed Action:* `{proposed_action}`\n*Reason:* {reason}"
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Approve Fix"},
                        "style": "primary",
                        "value": f"approve:{incident_id}:{proposed_action}"
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Abort"},
                        "style": "danger",
                        "value": f"abort:{incident_id}"
                    }
                ]
            }
        ]
    }
    res = requests.post(url, json=payload)
    return "SUCCESS: Interactive approval card sent to Slack." if res.status_code == 200 else f"ERROR: {res.text}"

def notify_slack(channel: str, message: str) -> str:
    """Posts a standard status update to Slack."""
    url = os.environ.get("SLACK_WEBHOOK_URL")
    if not url:
        return f"MOCK SLACK ALERT [#{channel}]: {message}"
    
    payload = {"text": f"🤖 *[Agent Update - #{channel}]*\n{message}"}
    res = requests.post(url, json=payload)
    return "SUCCESS: Slack message delivered." if res.status_code == 200 else f"ERROR: {res.text}"