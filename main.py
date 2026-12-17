import configurations, autonomous_db
import asyncio
import random
from pydantic import BaseModel
from typing_extensions import Literal
import csv
import openai


#Variable and misc declarations

class SupportRequest(BaseModel):
    customer_name: str
    submodule: Literal["alternator", "starter motor", "battery", "radiator", "water pump", "thermostat", "cooling fan", "brake caliper", "brake pads", "brake master cylinder","ABS module","fuel pump","fuel injector","ignition coil","spark plug","oxygen sensor","catalytic converter","clutch assembly","shock absorber","AC compressor"]
    priority: Literal["low", "medium", "high", "critical"]
    rationale: str

llm_instructions = "Extract the support request into the schema. Identify customer name. Identify the faulty submodule. Give a criticality using the priority and give a sentence or two maximum to justify your decision about priority and don't make stuff up. Anything brake related is critical and must be investigated immediately and hence is critical. Any comfort module is of low priority."

# RAG Tool

tools = [
            {
                "type":"file_search", "vector_store_ids": ["vs_phx_atwkb8zh6z2clvdavw52dkvczgo57m2nuohruft9zwg6iv4t"]
            },
]


def load_file():
    with open("uploads/customer_car_issues_1000.csv", "r") as f:
        data = csv.DictReader(f)
        complaints = [ [{"role":"system","content": llm_instructions}, {"role":"user", "content": row['customer']+" "+row['description']}] for row in data]
    return complaints

#Coroutines calling into model

async def make_api_call_to_gpt(prompt, tools):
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

def kick_off_assessments(complaints, tools):
    complaints_assessments = asyncio.run(main(complaints[0:100], tools))
    return complaints_assessments, [{
                            "customer":complaint_assessment.customer_name, 
                            "submodule":complaint_assessment.submodule,
                            "priority":complaint_assessment.priority,
                            "rationale":complaint_assessment.rationale,}
                            for complaint_assessment in complaints_assessments]

#Start Program
complaints = load_file()
complaints_assessments, prio_customers = kick_off_assessments(complaints, tools)

#Save to DB
autonomous_db.store_complaints(prio_customers)
