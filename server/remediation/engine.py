import time

class RemediationEngine:
    def remediate(self, incident):
        """
        Determines the appropriate remediation action for an incident.
        Returns a dictionary representing the action or None if no action is needed.
        """
        incident_type = incident.get("type", "")
        
        action_map = {
            "PaymentFailure": {
                "action": "Trigger automated email to user for payment method update",
                "safe": True
            },
            "FraudAlert": {
                "action": "Temporarily freeze account pending manual review",
                "safe": True
            },
            "GatewayTimeout": {
                "action": "Switch payment gateway to secondary provider (Backup-B)",
                "safe": True
            },
            "DatabaseError": {
                "action": "Restart read-replica pool & clear connection cache",
                "safe": True
            },
            "HighLatency": {
                "action": "Scale up worker ASG by 2 units",
                "safe": True
            }
        }
        
        if incident_type in action_map:
            remediation = action_map[incident_type]
            return {
                "action": remediation["action"],
                "safe": remediation["safe"],
                "timestamp": int(time.time()),
                "status": "SIMULATED"
            }
        
        return None
