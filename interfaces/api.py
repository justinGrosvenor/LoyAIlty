from fastapi import FastAPI, Depends
import uvicorn
from sentence_transformers import SentenceTransformer
import os
import asyncio


def get_agent():
    from core.agent import Agent
    return Agent()


app = FastAPI()

# Ensure embedding model is downloaded before starting
MODEL_PATH = "./models/all-MiniLM-L6-v2"
if not os.path.exists(MODEL_PATH):
    print("Downloading embedding model...")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    model.save(MODEL_PATH)
    print("Model downloaded and saved.")


@app.post("/chat")
async def chat_endpoint(user_input: str, agent=Depends(get_agent)):
    """Streams chat response with an animated typing indicator"""

    async def response_generator():
        for i in range(3):
            yield {"response": "...typing" + "." * (i % 3 + 1)}
            await asyncio.sleep(0.2)  # Simulated typing delay

        async for chunk in agent.process_user_input(user_input):
            yield {"response": chunk}

    return response_generator()


@app.get("/plugins")
def list_plugins(agent=Depends(get_agent)):
    return {"loaded_plugins": agent.plugin_loader.list_plugins()}


def start_api_server():
    """Starts the FastAPI server for external interaction."""
    uvicorn.run(app, host="0.0.0.0", port=8000)
