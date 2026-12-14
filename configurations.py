from openai import OpenAI, AsyncOpenAI
import os
from oci_genai_auth import OciUserPrincipalAuth
import httpx

#client = OpenAI(
client = AsyncOpenAI(
    base_url="https://inference.generativeai.us-phoenix-1.oci.oraclecloud.com/openai/v1",
    api_key="not-used",
    project="ocid1.generativeaiproject.oc1.phx.amaaaaaavrbf6jaac3clbl64cjtg4uolys7zjybkde5rbnzdkmkoj5kilaba",
    #http_client=httpx.Client(
    http_client=httpx.AsyncClient(
        auth=OciUserPrincipalAuth(
            config_file="~/.oci/config",
            profile_name="DEFAULT",
        )
    )
)
