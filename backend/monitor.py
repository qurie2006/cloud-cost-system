import boto3
from datetime import datetime, timedelta

INSTANCE_ID = "i-0ef6380cf00e78eda"

cloudwatch = boto3.client("cloudwatch", region_name="ap-south-1")

def get_cpu_history():
    response = cloudwatch.get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[{"Name": "InstanceId", "Value": INSTANCE_ID}],
        StartTime=datetime.utcnow() - timedelta(hours=20),
        EndTime=datetime.utcnow(),
        Period=60,
        Statistics=["Average"]
    )

    data = response["Datapoints"]

    if not data:
        return []

    # sort by time
    data = sorted(data, key=lambda x: x["Timestamp"])

    return [point["Average"] for point in data]