import boto3
import time
import os
from .base import BaseCollector
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()

class CloudWatchCollector(BaseCollector):
    def __init__(self):
        self.log_group = os.getenv("LOG_GROUP_NAME")
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.client = boto3.client("logs", region_name=self.region)

    def fetch_logs(self, minutes=15):
        if not self.log_group:
            print("ERROR: LOG_GROUP_NAME environment variable not set.")
            return []

        try:
            # CloudWatch expects timestamps in milliseconds
            end_time = int(time.time() * 1000)
            start_time = end_time - (minutes * 60 * 1000)

            print(f"DEBUG: Fetching logs from {self.log_group} between {start_time} and {end_time}")
            response = self.client.filter_log_events(
                logGroupName=self.log_group,
                startTime=start_time,
                endTime=end_time,
                limit=100
            )

            messages = [event["message"] for event in response.get("events", [])]
            return messages

        except ClientError as e:
            print(f"Error fetching logs from CloudWatch: {e}")
            return []
        except Exception as e:
            print(f"Unexpected error in CloudWatchCollector: {e}")
            return []
