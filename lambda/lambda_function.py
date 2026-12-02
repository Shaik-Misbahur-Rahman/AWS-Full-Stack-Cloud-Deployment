
import os
import time
import boto3
from datetime import datetime, timedelta, timezone

# Configuration from Lambda environment variables
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
BUCKET_NAME = os.environ["S3_BUCKET_NAME"]

logs = boto3.client("logs", region_name=AWS_REGION)


def lambda_handler(event, context):

    now = datetime.now(timezone.utc)
    start = now - timedelta(hours=24)

    start_time = int(start.timestamp() * 1000)
    end_time = int(now.timestamp() * 1000)

    log_groups = {
        "/shopsphere/backend": "backend",
        "/shopsphere/frontend": "frontend"
    }

    for log_group, folder in log_groups.items():

        # Wait until previous export tasks finish
        while True:
            response = logs.describe_export_tasks()

            active_tasks = [
                task for task in response.get("exportTasks", [])
                if task["status"]["code"] in ["RUNNING", "PENDING"]
            ]

            if not active_tasks:
                break

            time.sleep(10)

        # Create CloudWatch Logs export task
        response = logs.create_export_task(
            logGroupName=log_group,
            fromTime=start_time,
            to=end_time,
            destination=BUCKET_NAME,
            destinationPrefix=f"cloudwatch/{folder}/latest",
            taskName=f"ShopSphere-{folder}-{int(time.time())}"
        )

        task_id = response["taskId"]

        # Monitor export task status
        while True:

            task_response = logs.describe_export_tasks(
                taskId=task_id
            )

            task = task_response["exportTasks"][0]
            status = task["status"]["code"]

            if status == "COMPLETED":
                break

            if status in ["FAILED", "CANCELLED"]:
                raise Exception(
                    f"Export failed for {log_group}: "
                    f"{task['status'].get('message', status)}"
                )

            time.sleep(10)

    return {
        "statusCode": 200,
        "body": "CloudWatch logs exported successfully to S3"
    }
