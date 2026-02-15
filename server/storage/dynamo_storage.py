import boto3
import uuid
import time
import os
from botocore.exceptions import ClientError

class DynamoDBStorage:
    def __init__(self, table_name="sentinelIncidents"):
        # Allow separate region for DynamoDB if needed (e.g. global tables or cross-region access)
        self.region = os.getenv("DYNAMODB_REGION", os.getenv("AWS_REGION", "us-east-1"))
        self.dynamodb = boto3.resource("dynamodb", region_name=self.region)
        self.table = self.dynamodb.Table(table_name)

    def save(self, incident):
        try:
            # Create a copy so we don't mutate the original dictionary
            item = incident.copy()
            
            # Add Primary Key
            item["IncidentID"] = str(uuid.uuid4())
            
            # Add Timestamp
            item["timestamp"] = int(time.time())

            # Save to DynamoDB
            self.table.put_item(Item=item)
            print(f"DEBUG: Saved incident {item['IncidentID']} to DynamoDB.")
            
        except ClientError as e:
            print(f"ERROR: Failed to save incident to DynamoDB: {e}")
        except Exception as e:
            print(f"ERROR: Unexpected error in DynamoDBStorage: {e}")

    def get_all_incidents(self):
        try:
            # Note: Scan is expensive for large tables, but fine for this MVP
            response = self.table.scan()
            items = response.get("Items", [])
            
            # Sort by timestamp descending (newest first)
            items.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
            return items
            
        except ClientError as e:
            print(f"ERROR: Failed to fetch incidents from DynamoDB: {e}")
            return []
        except Exception as e:
            print(f"ERROR: Unexpected error in DynamoDBStorage: {e}")
            return []

    def update_remediation(self, incident_id, remediation_action):
        try:
            self.table.update_item(
                Key={'IncidentID': incident_id},
                UpdateExpression="SET remediation = :r",
                ExpressionAttributeValues={
                    ':r': remediation_action
                }
            )
            print(f"DEBUG: Updated incident {incident_id} with remediation: {remediation_action['action']}")
        except ClientError as e:
            print(f"ERROR: Failed to update remediation in DynamoDB: {e}")
        except Exception as e:
            print(f"ERROR: Unexpected error in DynamoDBStorage: {e}")
