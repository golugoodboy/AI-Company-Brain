#importing all the libraries for the programme
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '../.env'), override=True)

llm = HuggingFaceEndpoint(
    repo_id="HuggingFaceH4/zephyr-7b-beta",
    task="text-generation",
    max_new_tokens = 300,
    do_sample = False,
    temperature=0.1,
    repetition_penalty=1.1,
    streaming = True
)


model = ChatHuggingFace(llm=llm) 

