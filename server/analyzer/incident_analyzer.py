import re
from collections import Counter

RULES = [
    {
        "name": "PaymentFailure",
        "patterns": [r"payment declined", r"insufficient funds"],
        "root_cause": "User account issue or bank rejection",
        "suggested_action": "Notify user to update payment method"
    },
    {
        "name": "FraudAlert",
        "patterns": [r"fraud suspected", r"suspicious activity"],
        "root_cause": "Fraud detection system trigger",
        "suggested_action": "Freeze account and review transaction manually"
    },
    {
        "name": "GatewayTimeout",
        "patterns": [r"paymentgatewaytimeout", r"connection to provider timed out"],
        "root_cause": "Upstream payment provider outage",
        "suggested_action": "Switch to backup provider or retry with exponential backoff"
    },
    {
        "name": "DatabaseError",
        "patterns": [r"databaseconnectionerror", r"pool exhausted"],
        "root_cause": "Database overload or connection leak",
        "suggested_action": "Restart database pool or scale up database instance"
    },
    {
        "name": "HighLatency",
        "patterns": [r"high latency", r"slow response"],
        "root_cause": "Performance bottleneck",
        "suggested_action": "Inspect CPU usage and request volume"
    }
]
def normalize_log(log: str) -> str:
    log = log.lower()
    log = re.sub(r"\d+", "", log)            # remove numbers
    log = re.sub(r"[^\w\s]", "", log)        # remove symbols
    log = re.sub(r"\s+", " ", log)           # collapse spaces
    return log.strip()

def match_rule(log, rules):
    for rule in rules:
        for pattern in rule["patterns"]:
            if re.search(pattern, log):
                return rule
    return None

def calculate_severity(count):
    if count >= 10:
        return "CRITICAL"
    elif count >= 5:
        return "HIGH"
    elif count >= 2:
        return "MEDIUM"
    else:
        return "LOW"



class IncidentAnalyzer:
    def __init__(self, rules):
        self.rules = rules

    def analyze(self, logs):
        matches = []

        for log in logs:
            normalized = normalize_log(log)
            rule = match_rule(normalized, self.rules)
            if rule:
                matches.append(rule["name"])

        counts = Counter(matches)

        incidents = []

        for rule in self.rules:
            name = rule["name"]
            if name in counts:
                count = counts[name]
                incidents.append({
                    "type": name,
                    "count": count,
                    "severity": calculate_severity(count),
                    "root_cause": rule["root_cause"],
                    "suggested_action": rule["suggested_action"]
                })

        return incidents
