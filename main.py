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

llm_instructions = "Extract the support request into the schema. identify customer name and product if you can, look at previous support cases, assess priority and give the rationale for the priority you have decided. Use the high priority sparingly only in the worst case"

with open("uploads/customer_issues_1000.csv", "r") as f:
    data = csv.DictReader(f)
    complaints = [ [{"role":"system","content": llm_instructions}, {"role":"user", "content": row['Customer']+" "+row['issue description']}] for row in data]

async def make_api_call_to_gpt(prompt):
    tools_ = [
            {
                "type":"file_search", "vector_store_ids": ["vs_phx_7254v5b466qsredtyl4c62nf1uzi9d916n2dn4as1brz8oyv"]
            },
    ]

    #using a random waiting time to pause coroutines and spread them out over 30s so we dont spam endpoint and get throttled
    await asyncio.sleep(round(random.uniform(0, 30),1))

    response = await configurations.client.responses.parse(
        model="openai.gpt-oss-120b",
        input=prompt,
        tools=tools_,
        text_format=SupportRequest,
    )
    return response.output_parsed

async def main(inputs):
    tasks = [make_api_call_to_gpt(prompt) for prompt in inputs]
    return await asyncio.gather(*tasks)

complaints_assessments = asyncio.run(main(complaints[0:999]))

prio_customers = [{"customer":complaint_assessment.customer_name, 
                        "product":complaint_assessment.product,
                        "priority":complaint_assessment.priority,
                        "rationale":complaint_assessment.rationale,}
                        for complaint_assessment in complaints_assessments if complaint_assessment.priority == "high"]

print(f"My agent has done his triage, and has found {len(prio_customers)} issues of HIGH priority based on his RAG augmented opinion out of a total of {len(complaints_assessments)}\n")
print("With these guys:\n")
for cust in prio_customers:
    print(cust["customer"])
