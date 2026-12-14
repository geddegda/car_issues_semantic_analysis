import configurations
import asyncio
import random
from pydantic import BaseModel
from typing_extensions import Literal
import csv
import openai

class SupportRequest(BaseModel):
    customer_name: str
    product: str
    priority: Literal["low", "medium", "high"]
    rationale: str

llm_instructions = "Extract the support request into the schema. Identify customer name and look at Vector Store tool results only to assess priority. Tell me where you have found clues in the vector store so a human can double check. Don't make stuff up. Use High priority sparingly."

tools = [
            {
                "type":"file_search", "vector_store_ids": ["vs_phx_vfei0ws6hdxb7nvsplnk7lrkoovniblmzoyidpi8vrpvxcsx"]
            },
]

with open("uploads/automotive_customer_queries.csv", "r") as f:
    data = csv.DictReader(f)
    complaints = [ [{"role":"system","content": llm_instructions}, {"role":"user", "content": row['customer']+" "+row['description']}] for row in data]



async def make_api_call_to_gpt(prompt, tools):

    #using a random waiting time to pause coroutines and spread them out over so we dont spam endpoint and get throttled
    await asyncio.sleep(round(random.uniform(0, 10),1))

    response = await configurations.client.responses.parse(
        model="openai.gpt-oss-120b",
        input=prompt,
        tools=tools,
        text_format=SupportRequest,
    )
    return response.output_parsed

async def main(inputs, tools):
    tasks = [make_api_call_to_gpt(prompt, tools) for prompt in inputs]
    return await asyncio.gather(*tasks)

complaints_assessments = asyncio.run(main(complaints[0:20], tools))

prio_customers = [{"customer":complaint_assessment.customer_name, 
                        "product":complaint_assessment.product,
                        "priority":complaint_assessment.priority,
                        "rationale":complaint_assessment.rationale,}
                        for complaint_assessment in complaints_assessments if complaint_assessment.priority == "high"]

print(f"My agent has done his triage, and has found {len(prio_customers)} issues of HIGH priority based on his RAG augmented opinion out of a total of {len(complaints_assessments)}\n")

for cust in prio_customers:
    print(f"Prio: {cust["priority"]}, Customer: {cust["customer"]}, rationale:{cust["rationale"]}")
    print("\n")
