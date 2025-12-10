import boto3
import json
import datetime
from botocore.exceptions import ClientError

def generate_UserQuery(query: str) -> str:
    """
    Generate a brief explanation of the query like a 10-year expert on that model using Mistral model.
    """
    client = boto3.client(
        "bedrock-runtime",
        region_name="ap-southeast-2",
        config=boto3.session.Config(retries={'max_attempts': 5, 'mode': 'standard'})
    )

    # Use Mistral model (more accessible)
    model_id = "mistral.mistral-large-2402-v1:0"

    prompt = f"Describe briefly as a 10-year expert in that topic: {query}."

    # Mistral uses this instruction-style format
    formatted_prompt = f"<s>[INST] {prompt} [/INST]"

    native_request = {
        "prompt": formatted_prompt,
        "max_tokens": 212,
        "temperature": 0.5
    }

    request = json.dumps(native_request)

    try:
        response = client.invoke_model(modelId=model_id, body=request)
    except (ClientError, Exception) as e:
        print(f"ERROR: Can't invoke '{model_id}'. Reason: {e}")
        return None

    model_response = json.loads(response["body"].read())
    # Mistral outputs are under "outputs"
    response_text = model_response["outputs"][0]["text"]
    return response_text


def save_Userquery_to_s3(generated_content: str, bucket: str, key: str):
    s3 = boto3.client('s3')
    try:
        s3.put_object(Bucket=bucket, Key=key, Body=generated_content)
        print(f"Successfully saved to s3://{bucket}/{key}")
    except Exception as e:
        print(f"Error saving to S3: {e}")


# if __name__ == "__main__":
#     query = "Quantum computing"
#     result = generate_UserQuery(query)
#     if result:
#         print("Generated response:")
#         print(result)

#         # Example S3 saving
#         current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
#         s3_bucket = "brainstorm-user-queries"  # change to your bucket
#         s3_key = f"users-output/{query.replace(' ', '_')}_{current_time}.txt"

#         save_Userquery_to_s3(result, s3_bucket, s3_key)
#     else:
#         print("No response generated.")
