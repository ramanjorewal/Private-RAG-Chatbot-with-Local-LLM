import boto3
import os
import datetime
import uuid
import config

# Default to the DYNAMODB_TABLE from config; allow override with LOG_TABLE env var
LOG_TABLE = os.environ.get("LOG_TABLE", config.DYNAMODB_TABLE)
AWS_REGION = getattr(config, "AWS_REGION", os.environ.get("AWS_REGION", "us-east-1"))


def log_interaction(user, question, answer, sources=None, session_id=None):
    """
    Log an interaction to DynamoDB.

    Args:
        user: dict or string representing the user (if dict, 'username' key is used).
        question: str
        answer: str
        sources: list or dict with sources (optional)
        session_id: optional session_id string to use as partition key (if not provided one is generated)
    """
    try:
        # Quick guard: ensure AWS credentials are present
        if not (os.getenv("AWS_ACCESS_KEY_ID") and os.getenv("AWS_SECRET_ACCESS_KEY")):
            print("AWS credentials not configured in environment; skipping logging")
            return

        # Init DynamoDB resource using the configured region
        dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
        table = dynamodb.Table(LOG_TABLE)

        # Normalize user value
        if isinstance(user, dict):
            user_id = user.get("username", "anonymous")
        else:
            user_id = str(user) if user is not None else "anonymous"

        # Ensure session_id exists (table schemas in your account used session_id as partition key)
        if not session_id:
            session_id = str(uuid.uuid4())

        # Some tables use an item sort key (e.g., item_id). Provide it to be safe.
        item_id = str(uuid.uuid4())

        item = {
            "user_id": user_id,
            "session_id": session_id,
            "item_id": item_id,
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "question": question,
            "answer": answer,
            "sources": sources if sources is not None else []
        }

        # Put item
        table.put_item(Item=item)

        print(f"✅ Logged to DynamoDB table '{LOG_TABLE}' (session_id={session_id}, item_id={item_id})")

    except Exception as e:
        # Print the error for debugging (non-fatal)
        print(f"⚠️  Logging failed (non-critical): {e}")
