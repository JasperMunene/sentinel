# Sentinel 🛡️
**Smart Incident Triage & Auto-Remediation System**

---

## 🧐 Problem Statement

In modern, high-volume payment processing environments, **Every Second Counts**.

Manual incident response is often too slow. When a payment gateway times out or a fraud spike occurs, engineers are flooded with alerts, leading to **alert fatigue** and delayed response times (MTTR). This delay results in failed transactions, frustrated customers, and direct revenue loss.

**Sentinel** solves this by automating the entire incident lifecycle:
1.  **Detecting** issues in real-time from logs.
2.  **Triaging** incidents by severity and root cause.
3.  **Auto-Remediating** known issues instantly without human intervention.
4.  **Visualizing** the health of the system on a live dashboard.

---

## 🏗️ Architecture

Sentinel follows a decoupled, event-driven architecture designed for reliability and scalability.

```ascii
+-------------------+       +-------------------+
|  CloudWatch Logs  |       | Payment Simulator |
+-------------------+       +-------------------+
          |                           |
          v                           v
+---------------------------------------------------+
|              Sentinel Backend (FastAPI)           |
|                                                   |
|  +---------------+      +----------------------+  |
|  | Log Collector | ---> |   Incident Analyzer  |  |
|  +---------------+      +----------+-----------+  |
|                                    |              |
|                                    v              |
|                         +----------------------+  |
|                         |  Remediation Engine  |  |
|                         +----------+-----------+  |
|                                    |              |
|                                    v              |
|                         +----------------------+  |
|                         |       Notifier       |  |
|                         +----------------------+  |
+------------------------------------+--------------+
                                     |
                                     v
+---------------------------------------------------+
|               Persistence & Dashboard             |
|                                                   |
|  +---------------+      +----------------------+  |
|  |    DynamoDB   | <--- |   Next.js Frontend   |  |
|  +---------------+      +----------------------+  |
+---------------------------------------------------+
```

---

## 🚀 Features

### 1. Multi-Source Log Ingestion
-   **CloudWatch Integration**: Seamlessly pulls logs from AWS Lambda/EC2.
-   **High-Volume Simulation**: Built-in `LocalCollector` simulates realistic payment traffic (Auth, Capture, Refund) and edge cases.

### 2. Intelligent Analysis & Triage
-   **Regex-Based Detection**: Identifies specific patterns like `PaymentGatewayTimeout`, `FraudSuspected`, and `DatabasePoolExhausted`.
-   **Dynamic Severity Scoring**: automatically promotes incidents from LOW to CRITICAL based on frequency.

### 3. Auto-Remediation ⛑️
-   **Self-Healing**: The `RemediationEngine` maps incidents to safe, pre-approved actions.
    -   *Example*: `GatewayTimeout` -> **Switch to Backup Provider**
    -   *Example*: `FraudAlert` -> **Freeze Account**
-   **Audit Trail**: All automated actions are logged to DynamoDB for compliance.

### 4. Modern Observability Dashboard
-   **Real-Time UI**: Built with **Next.js 16** and **Tailwind CSS v4**.
-   **Live Updates**: Auto-refreshes every 30s to show the pulse of the system.
-   **Action Visibility**: Clearly displays which incidents were auto-remediated.

### 5. Data Persistence (DynamoDB)
Sentinel persists all detected incidents to an **AWS DynamoDB** table named `sentinelIncidents` for historical analysis and audit trails.

**Schema:**
-   **Partition Key**: `IncidentID` (String, UUID)
-   **Attributes**:
    -   `type`: Incident type (e.g., `PaymentFailure`)
    -   `severity`: CRITICAL, HIGH, MEDIUM, LOW
    -   `count`: Frequency of the log pattern
    -   `root_cause`: Presumed cause based on rules
    -   `suggested_action`: Recommended manual step
    -   `timestamp`: Epoch timestamp of detection
    -   `remediation`: JSON object containing the simulated action taken

This NoSQL design allows for high-throughput writes during incident spikes and fast retrieval for the dashboard.

---

## ⚙️ Setup

### Prerequisites
-   Python 3.10+
-   Node.js 18+
-   AWS Credentials (optional for local simulation)

### 1. Backend (Server)

```bash
cd server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Start the API and Simulation Loop
python -m api.main
```
*Runs on `http://localhost:8000`.*

### 2. Frontend (Client)

```bash
cd client
npm install

# Start the Dashboard
npm run dev
```
*Runs on `http://localhost:3000`.*

---

## Demo Screenshots


| **Live Dashboard** |         **Slack Integration**          |
|:---:|:--------------------------------------:|
| ![Dashboard Overview](/docs/dashboard.png) | ![Remediation Action](/docs/slack.png) |
| *Real-time view of payment traffic and incidents* |         *Slack notifications*          |

---

##  Lessons Learned

Building Sentinel highlighted several key observability principles:

1.  **Simulation Accelerates Resilience**:
    -   By simulating "rare" events like Gateway Timeouts, we could robustly test our remediation logic without waiting for a real outage.
    -   *Takeaway*: If you can't simulate it, you can't rely on it.

2.  **Decoupling is Critical**:
    -   Separating the `LogCollector`, `Analyzer`, and `RemediationEngine` allowed us to iterate on detection rules without redeploying the ingestion pipeline.
    -   *Takeaway*: Monolithic monitoring scripts are fragile; pipelines are robust.

3.  **Auto-Remediation Requires Trust**:
    -   We implemented a "Safe Action" flag to ensure the system only creates low-risk changes automatically.
    -   *Takeaway*: Start with notification-only remediation, then graduate to automated actions as confidence grows.
