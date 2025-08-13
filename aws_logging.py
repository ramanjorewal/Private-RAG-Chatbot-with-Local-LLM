import boto3
import datetime
import os
import uuid
import config

AWS_REGION = getattr(config, "AWS_REGION", os.environ.get("AWS_REGION", "us-east-1"))
LOG_TABLE = os.environ.get("LOG_TABLE", config.DYNAMODB_TABLE)


def log_interaction(user_id=None, session_id=None, question=None, answer=None, sources=None):
    """
    Simple wrapper to log interactions. Accepts user_id/session_id explicitly (backward compatible).
    If session_id is None, a new UUID is generated.
    """
    try:
        if not (os.getenv("AWS_ACCESS_KEY_ID") and os.getenv("AWS_SECRET_ACCESS_KEY")):
            print("AWS credentials not configured in environment; skipping logging")
            return

        dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
        table = dynamodb.Table(LOG_TABLE)

        if not session_id:
            session_id = str(uuid.uuid4())
        if not user_id:
            user_id = "anonymous"

        item_id = str(uuid.uuid4())

        item = {
            "user_id": user_id,
            "session_id": session_id,
            "item_id": item_id,
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "question": question or "",
            "answer": answer or "",
            "sources": sources if sources is not None else []
        }

        table.put_item(Item=item)
        print(f"✅ Logged to DynamoDB table '{LOG_TABLE}' (session_id={session_id}, item_id={item_id})")
    except Exception as e:
        print(f"⚠️  aws_logging.log_interaction failed: {e}")
