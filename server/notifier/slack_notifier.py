import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()

class SlackNotifier:
    def __init__(self, webhook_url=None):
        self.webhook_url = webhook_url or os.getenv("SLACK_WEBHOOK_URL")

    def send(self, incident):
        if not self.webhook_url:
            print("WARNING: SLACK_WEBHOOK_URL not set. Skipping Slack notification.")
            return

        payload = {
            "text": f"🚨 *Sentinel Incident Detected*",
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"🚨 {incident['type']}"
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Severity:*\n{incident['severity']}"
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Count:*\n{incident['count']}"
                        }
                    ]
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Root Cause:*\n{incident['root_cause']}"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Suggested Action:*\n{incident['suggested_action']}"
                    }
                }
            ]
        }

        try:
            response = requests.post(
                self.webhook_url,
                data=json.dumps(payload),
                headers={'Content-Type': 'application/json'}
            )
            response.raise_for_status()
            print(f"Sent Slack notification for {incident['type']}")
        except Exception as e:
            print(f"Failed to send Slack notification: {e}")

    def send_remediation(self, incident, action):
        if not self.webhook_url:
            return

        message = {
            "text": f"⛑️ *Auto-Remediation Simulated*\n"
                    f"*Incident:* {incident.get('type')}\n"
                    f"*Action:* {action['action']}\n"
                    f"*Status:* {action['status']}"
        }

        try:
            requests.post(
                self.webhook_url,
                json=message,
                headers={'Content-Type': 'application/json'}
            )
            print(f"Sent Slack remediation for {incident['type']}")
        except Exception as e:
            print(f"Failed to send Slack remediation: {e}")
