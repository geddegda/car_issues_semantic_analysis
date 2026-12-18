import configurations

import asyncio
import random
from pydantic import BaseModel
from typing_extensions import Literal
import csv
import openai


#Variable and misc declarations

class SupportRequest(BaseModel):
    customer_name: str
    submodule:  Literal["Brakes","ABS","Engine","Electrical","Comfort","Chassis","Clutch","Gearbox","Fuel System","Steering"]
    priority: Literal["low", "medium", "high", "critical"]
    rationale: str

llm_instructions = "You are a helpful mechanic, you assess the customer complain and give a criticality using the priority field and justify your decision about priority using the rationale field. You use your tool file_search to make your assessments, you look at prior cases similar to the customer's and match. You also extract the customer name and the submodule most likely related to the issue. Any comfort module related issue is usually low criticality, and any issue involving ABS, petrol or brakes are usually critical"

# RAG Tool

tools = [
            {"type":"file_search", "vector_store_ids": ["vs_phx_atwkb8zh6z2clvdavw52dkvczgo57m2nuohruft9zwg6iv4t"]}
        ,]


def load_file():
    with open("uploads/customer_car_issues_1000.csv", "r") as f:
        data = csv.DictReader(f)
        list_of_prompts_with_complaints = [ [{"role":"system","content": llm_instructions}, {"role":"user", "content": "This is the customer complain entry:"+row['customer']+" "+row['description']+ " "+row['submodule']}] for row in data]
    return list_of_prompts_with_complaints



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
    complaints_assessments = asyncio.run(main(complaints[0:200], tools))
    return [{"customer":complaint_assessment.customer_name, 
             "submodule":complaint_assessment.submodule,
             "priority":complaint_assessment.priority,
             "rationale":complaint_assessment.rationale,} for complaint_assessment in complaints_assessments]



#Get the list of prompts
list_of_prompts_with_complaints = load_file()

#Start the program, send all the prompts to LLM and gather the assessments
list_of_complaints_assessed = kick_off_assessments(list_of_prompts_with_complaints, tools)

#Save to DB
with configurations.connection as connection:
    with connection.cursor() as cursor:
        print("Kicking off a save in ADB")
        try:
            cursor.executemany("""insert into guillaume.complaints_assessments (id, customer, submodule, priority, rationale) values (seq_complaints.NEXTVAL, :customer, :submodule, :priority, :rationale)""", list_of_complaints_assessed)
        except Exception as e:
            print(e)
        else:
            print(cursor.rowcount, "Rows inserted")
    connection.commit()
