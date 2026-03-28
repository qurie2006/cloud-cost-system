import boto3

INSTANCE_ID = "i-0ef6380cf00e78eda"

ec2 = boto3.client("ec2", region_name="ap-south-1")


def stop_instance():
    print("Stopping instance to reduce cloud cost...")
    ec2.stop_instances(InstanceIds=[INSTANCE_ID])
    print("Instance stop request sent.")


def start_instance():
    print("Starting instance...")
    ec2.start_instances(InstanceIds=[INSTANCE_ID])
    print("Instance start request sent.")