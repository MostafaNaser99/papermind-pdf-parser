
import boto3
from functools import lru_cache

AWS_REGION = "eu-north-1"
GEMINI_PARAMETER_NAME = "/papermind/gemini-api-key"


@lru_cache(maxsize=1)
def get_gemini_api_key():

    ssm_client = boto3.client(
        "ssm",
        region_name=AWS_REGION
    )

    response = ssm_client.get_parameter(
        Name=GEMINI_PARAMETER_NAME,
        WithDecryption=True
    )

    return response["Parameter"]["Value"]
