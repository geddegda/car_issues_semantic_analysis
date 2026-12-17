from openai import OpenAI, AsyncOpenAI
from oci_genai_auth import OciUserPrincipalAuth
import httpx
import os

client = AsyncOpenAI(
    base_url="https://inference.generativeai.us-phoenix-1.oci.oraclecloud.com/openai/v1",
    api_key="not-used",
    project=os.environ['OCIPROJECT'],
    http_client=httpx.AsyncClient(
        auth=OciUserPrincipalAuth(
            config_file="~/.oci/config",
            profile_name="DEFAULT",
        )
    )
)
