from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import os

from collector.local_collector import LocalLogCollector
from collector.cloudwatch_collector import CloudWatchCollector
from analyzer.incident_analyzer import IncidentAnalyzer, RULES
from notifier.console_notifier import ConsoleNotifier
from notifier.slack_notifier import SlackNotifier
from storage.dynamo_storage import DynamoDBStorage
from remediation.engine import RemediationEngine

# Initialize dependencies
collector_type = os.getenv("COLLECTOR_TYPE", "local")

if collector_type == "cloudwatch":
    print(f"Initializing CloudWatch Collector (Region: {os.getenv('AWS_REGION')})")
    collector = CloudWatchCollector()
else:
    print("Initializing Local Collector")
    collector = LocalLogCollector()

analyzer = IncidentAnalyzer(RULES)
console_notifier = ConsoleNotifier()
slack_notifier = SlackNotifier()
storage = DynamoDBStorage()
remediation_engine = RemediationEngine()

async def sentinel_job():
    """Background task to run the Sentinel logic periodically."""
    while True:
        try:
            print("--- Running Sentinel Job ---")
            logs = collector.fetch_logs()
            print(f"DEBUG: Fetched {len(logs)} logs.")

            incidents = analyzer.analyze(logs)
            print(f"DEBUG: Detected {len(incidents)} incidents.")

            for incident in incidents:
                # 1. Notify
                console_notifier.send(incident)
                slack_notifier.send(incident)
                
                # 2. Determine Remediation
                remediation = remediation_engine.remediate(incident)
                
                # 3. Save to Storage (with remediation info if available)
                if remediation:
                    incident["remediation"] = remediation
                    slack_notifier.send_remediation(incident, remediation)
                    print(f"DEBUG: Remediation simulated: {remediation['action']}")
                
                storage.save(incident)
            
        except Exception as e:
            print(f"ERROR in Sentinel Job: {e}")
        
        # Wait for 5 minutes (or 60 seconds for demo purposes)
        await asyncio.sleep(60)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Launch background task
    task = asyncio.create_task(sentinel_job())
    yield
    # Shutdown: Cancel task (optional cleanup)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("Sentinel Job stopped.")

app = FastAPI(title="Sentinel API", lifespan=lifespan)

# CORS - Allow the Next.js frontend to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/incidents")
def get_incidents():
    """Fetch all incidents from DynamoDB."""
    return storage.get_all_incidents()

if __name__ == "__main__":
    import uvicorn
    # Use 0.0.0.0 to be accessible externally if needed
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
