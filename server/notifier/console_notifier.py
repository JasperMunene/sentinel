class ConsoleNotifier:
    def send(self, incident):
        print("\n--- INCIDENT DETECTED ---")
        print(f"Error: {incident['type']}")
        print(f"Severity: {incident['severity']}")
        print(f"Count: {incident['count']}")
        print(f"Root Cause: {incident['root_cause']}")
