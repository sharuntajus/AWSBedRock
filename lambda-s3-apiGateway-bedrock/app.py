import boto3
import json
import datetime
import json

from botocore.exceptions import ClientError

def generate_UserQuery(query:str)->str:
    # Create a Bedrock Runtime client in the AWS Region of your choice.
    client = boto3.client("bedrock-runtime",
                         region_name="ap-southeast-2",
                         config=boto3.session.Config(
                            retries={'max_attempts': 5, 'mode': 'standard'})
                        )

    # Set the model ID, e.g., Claude 3 Haiku.
    model_id = "anthropic.claude-3-haiku-20240307-v1:0"

    # Define the prompt for the model.
    prompt = f"Describe briefly as a 10years expert in that topic: {query}."

    # Format the request payload using the model's native structure.
    native_request = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 212,
        "temperature": 0.5,
        "messages": [
            {
                "role": "user",
                "content": [{"type": "text", "text": prompt}],
            }
        ],
    }

    # Convert the native request to JSON.
    request = json.dumps(native_request)

    try:
        # Invoke the model with the request.
        response = client.invoke_model(modelId=model_id, body=request)

    except (ClientError, Exception) as e:
        print(f"ERROR: Can't invoke '{model_id}'. Reason: {e}")
        exit(1)

    # Decode the response body.
    model_response = json.loads(response["body"].read())

    # Extract and print the response text.
    response_text = model_response["content"][0]["text"]
    ##print(response_text)
    return response_text

def save_Userquery_to_s3(generated_content: str, bucket: str, key: str):
    s3=boto3.client('s3')
    try:
        s3.put_object(Bucket=bucket, Key=key, Body=generated_content)
        print(f"Successfully saved to s3://{bucket}/{key}")
    except Exception as e:
        print(f"Error saving to S3: {e}")

def lambda_handler(event, context):
    event=json.loads(event['body'])
    user_query = event.get('query')
    response = generate_UserQuery(query=user_query)
    if response:
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        #response = f"{response}\n\nResponse generated on: {current_time}"
        s3_key = f"users-output/{user_query.replace(' ', '_')}_{current_time.replace(' ', '_').replace(':', '-')}.txt"
        s3_bucket = "brainstorm-user-queries"

        save_Userquery_to_s3(generated_content=response, bucket=s3_bucket, key=s3_key)
        return {
            'statusCode': 200,
            'body': json.dumps({"message": "query generation completed successfully"})
        }
    else:
        response = "No response generated from the model."
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Failed to generate query'})
        }
        
if __name__ == "__main__":
    query = "Quantum computing"
    result = generate_UserQuery(query)
    print("Generated response:")
    print(result)