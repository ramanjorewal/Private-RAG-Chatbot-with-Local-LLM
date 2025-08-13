#!/usr/bin/env python3
"""
Check Session IDs

This script checks for multiple entries with the same session ID in the DynamoDB table.
"""

import boto3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to DynamoDB
dynamodb = boto3.resource(
    'dynamodb',
    region_name=os.getenv('AWS_REGION', 'us-east-1'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

# Get the table
table_name = os.getenv('DYNAMODB_TABLE', 'chat_logs')
table = dynamodb.Table(table_name)

print(f"Scanning table: {table_name}")

# Scan the table
response = table.scan()
items = response.get('Items', [])

# Continue scanning if we have more items (pagination)
while 'LastEvaluatedKey' in response:
    response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
    items.extend(response.get('Items', []))

print(f"Found {len(items)} items in the table.")

# Debug: Print all items to check their structure
print("\nDebug - All items:")
for i, item in enumerate(items):
    print(f"  Item {i+1}:")
    print(f"    User ID: {item.get('user_id', 'N/A')}")
    print(f"    Session ID: {item.get('session_id', 'N/A')}")
    print(f"    Timestamp: {item.get('timestamp', 'N/A')}")
    print(f"    Question: {item.get('question', 'N/A')[:30]}..." if len(item.get('question', '')) > 30 else f"    Question: {item.get('question', 'N/A')}")
    print(f"    Item ID: {item.get('item_id', 'N/A')}")
    print()

# Group items by session ID
session_ids = {}
for item in items:
    sid = item.get('session_id', '')
    timestamp = item.get('timestamp', '')
    
    # Skip items with empty session ID or timestamp
    if not sid or not timestamp:
        print(f"Warning: Skipping item with missing session_id or timestamp: {item}")
        continue
        
    if sid in session_ids:
        session_ids[sid].append({
            'timestamp': timestamp,
            'question': item.get('question', ''),
            'item_id': item.get('item_id', '')
        })
    else:
        session_ids[sid] = [{
            'timestamp': timestamp,
            'question': item.get('question', ''),
            'item_id': item.get('item_id', '')
        }]

# Print sessions with multiple entries
print("\nSessions with multiple entries:")
found_multiple = False
for sid, entries in session_ids.items():
    if len(entries) > 1:
        found_multiple = True
        print(f"  Session ID: {sid} ({len(entries)} entries)")
        for entry in entries:
            print(f"    - {entry['timestamp']}: {entry['question'][:30]}..." if len(entry['question']) > 30 else f"    - {entry['timestamp']}: {entry['question']}")

if not found_multiple:
    print("  No sessions with multiple entries found.")
    print("  This means each chat is being stored with a unique session ID.")
    print("  To fix this, we need to ensure the same session ID is used for all chats from the same user.")

# Print all session IDs
print("\nAll Session IDs:")
for sid, entries in session_ids.items():
    print(f"  {sid}: {len(entries)} entries")
    
# Print the total number of items and unique session IDs
print(f"\nTotal items in table: {len(items)}")
print(f"Total unique session IDs: {len(session_ids)}")

# Check if the session_id.txt file exists and print its content
session_file = os.path.join(os.path.dirname(__file__), 'session_id.txt')
if os.path.exists(session_file):
    try:
        with open(session_file, 'r') as f:
            current_session_id = f.read().strip()
            print(f"\nCurrent session ID from file: {current_session_id}")
            
            # Check if this session ID exists in the table
            if current_session_id in session_ids:
                print(f"  This session ID has {len(session_ids[current_session_id])} entries in the table")
            else:
                print("  This session ID does not exist in the table")
    except Exception as e:
        print(f"\nError reading session ID file: {e}")
else:
    print("\nNo session_id.txt file found")