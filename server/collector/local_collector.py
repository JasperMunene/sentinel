import random
import time
from .base import BaseCollector

class LocalLogCollector(BaseCollector):
    def fetch_logs(self, minutes=15):
        # Simulate a burst of logs from a payments system
        
        users = ["user_123", "user_456", "user_789", "merchant_abc"]
        actions = ["Authorize", "Capture", "Refund", "Void"]
        amounts = ["$10.00", "$45.50", "$120.00", "$999.00"]
        
        templates = [
            ("INFO", "Transaction {id} for {amount} - {action} successful"),
            ("INFO", "Transaction {id} for {amount} - {action} successful"),
            ("INFO", "Transaction {id} for {amount} - {action} successful"),
            ("WARN", "High latency ({lat}ms) processing transaction {id}"),
            ("ERROR", "Payment declined: Insufficient funds for user {user}"),
            ("ERROR", "Payment declined: Fraud suspected for transaction {id}"),
            ("CRITICAL", "PaymentGatewayTimeout: Connection to provider timed out"),
            ("CRITICAL", "DatabaseConnectionError: Pool exhausted"),
        ]
        
        generated_logs = []
        # Generate 10-20 logs
        count = random.randint(10, 20)
        
        for _ in range(count):
            level, tmpl = random.choice(templates)
            log_msg = tmpl.format(
                id=f"txn_{random.randint(1000,9999)}",
                amount=random.choice(amounts),
                action=random.choice(actions),
                user=random.choice(users),
                lat=random.randint(200, 2000)
            )
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            generated_logs.append(f"{timestamp} {level} {log_msg}")
            
        return generated_logs
