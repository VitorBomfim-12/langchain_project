from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

import os, dotenv

dotenv.load_dotenv()    
def create_caronte_agent(prompt : str, responseType, tools : list):
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"))

   

    agent = create_agent(model=model,
                        system_prompt=prompt,
                        tools=tools,
                        response_format= responseType)
    return agent