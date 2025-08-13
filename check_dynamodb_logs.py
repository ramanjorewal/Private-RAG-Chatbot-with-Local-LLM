#!/usr/bin/env python3
"""
Check DynamoDB Logs

This script checks the contents of the DynamoDB chat_logs table
to help troubleshoot logging issues.
"""

import boto3
import os
import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Print environment variables for debugging
print(f"AWS_ACCESS_KEY_ID: {'✅ Set' if os.getenv('AWS_ACCESS_KEY_ID') else '❌ Not set'}")
print(f"AWS_SECRET_ACCESS_KEY: {'✅ Set' if os.getenv('AWS_SECRET_ACCESS_KEY') else '❌ Not set'}")
print(f"AWS_REGION: {os.getenv('AWS_REGION', '')}")
print(f"DYNAMODB_TABLE: {os.getenv('DYNAMODB_TABLE', '')}")
print("\n")

# Connect to DynamoDB
try:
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
    
    # Scan the table (Note: This requires scan permission)
    try:
        response = table.scan()
        items = response.get('Items', [])
        
        if not items:
            print("❌ No items found in the table.")
            print("This could mean:")
            print("1. The table is empty")
            print("2. You don't have scan permissions")
            print("3. The table doesn't exist")
        else:
            print(f"✅ Found {len(items)} items in the table.")
            
            # Print each item
            for i, item in enumerate(items):
                print(f"\nItem {i+1}:")
                print(f"  User ID: {item.get('user_id', 'N/A')}")
                print(f"  Session ID: {item.get('session_id', 'N/A')}")
                print(f"  Timestamp: {item.get('timestamp', 'N/A')}")
                
                # Truncate question and answer for display
                question = item.get('question', '')
                if len(question) > 50:
                    question = question[:47] + '...'
                print(f"  Question: {question}")
                
                answer = item.get('answer', '')
                if len(answer) > 50:
                    answer = answer[:47] + '...'
                print(f"  Answer: {answer}")
                
                # Format sources
                sources = item.get('sources', [])
                sources_str = ', '.join(sources[:2])
                if len(sources) > 2:
                    sources_str += f', ... ({len(sources) - 2} more)'
                print(f"  Sources: {sources_str}")
                print("  " + "-"*50)
            
    except Exception as e:
        print(f"❌ Error scanning table: {e}")
        print("This likely means you don't have scan permissions.")
        print("To fix this, add the 'dynamodb:Scan' permission to your IAM user or role.")
        
except Exception as e:
    print(f"❌ Error connecting to DynamoDB: {e}")
    print("Please check your AWS credentials and network connection.")

print("\n")
print("Troubleshooting Tips:")
print("1. If no items are found, check that you're using the correct table name")
print("2. Verify that your AWS credentials have the necessary permissions")
print("3. Make sure you're connecting to the correct AWS region")
print("4. If you see permission errors, update your IAM policies")
print("5. If you see connection errors, check your network settings")