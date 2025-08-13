import boto3
import os
import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Print environment variables for debugging
print(f"AWS_ACCESS_KEY_ID: {'*' * len(os.getenv('AWS_ACCESS_KEY_ID', ''))}")
print(f"AWS_SECRET_ACCESS_KEY: {'*' * len(os.getenv('AWS_SECRET_ACCESS_KEY', ''))}")
print(f"AWS_REGION: {os.getenv('AWS_REGION', '')}")
print(f"DYNAMODB_TABLE: {os.getenv('DYNAMODB_TABLE', '')}")

# Connect to DynamoDB
dynamodb = boto3.resource(
    'dynamodb',
    region_name=os.getenv('AWS_REGION', 'us-east-1'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

# Get the table
table_name = os.getenv('DYNAMODB_TABLE', 'chat_logs')
print(f"Connecting to table: {table_name}")

try:
    # Get table reference without loading it (which requires DescribeTable permission)
    table = dynamodb.Table(table_name)
    
    # Add a test item
    session_id = f"session_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}_test_user"
    test_item = {
        'user_id': 'test_user',
        'session_id': session_id,
        'timestamp': datetime.datetime.utcnow().isoformat(),
        'question': 'Test question',
        'answer': 'Test answer',
        'sources': ['test_source']
    }
    
    print("Adding test item to DynamoDB...")
    table.put_item(Item=test_item)
    print("Test item added successfully!")
    print("Note: We're not verifying if the item was added as that requires scan permission.")
    
except Exception as e:
    print(f"Error: {e}")