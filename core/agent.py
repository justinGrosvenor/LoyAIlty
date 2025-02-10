import asyncio
import threading
from queue import Queue
from core.task_manager import TaskManager
from core.plugin_loader import PluginLoader
from core.llm.LLMEngine import LLMEngine
from core.memory import MemoryStore
from interfaces.api import start_api_server
from core.prompt_formatter import PromptFormatter
from core.db.database import get_agent_by_id
from config.settings import settings


class Agent:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Agent, cls).__new__(cls)
            cls._instance.__init__()
        return cls._instance

    def __init__(self):
        self.task_manager = TaskManager()
        self.plugin_loader = PluginLoader()
        self.llm = LLMEngine()
        print("✅ LLMEngine initialized.")
        self.memory = MemoryStore()
        print("✅ MemoryStore initialized.")
        self.model_lock = threading.Lock()
        self.event_queue = Queue()
        self.loop = None

    async def process_user_input(
            self,
            user_input: str,
            agent_id: int,
            session_id: int,
            role="default",
            mode="chat",
            response_format="text"
    ) -> str:
        """
        Processes user input, formats the prompt, and generates an AI response.

        :param session_id:
        :param agent_id:
        :param user_input: The user's input message.
        :param role: The AI role/persona (e.g., "python_expert", "teacher").
        :param mode: "chat" for conversation, "plugin" for structured output.
        :param response_format: "text" or "json".
        :return: AI-generated response.
        """
        try:

            context = self.memory.retrieve_relevant_context_combined(
                agent_id=agent_id,
                query=user_input,
                top_k=settings.TOP_K
            )
            print(f"💾 Context: {context}")
        except Exception as e:
            print(f"⚠️ Error retrieving context: {e}")
            context = []

        agent_info = get_agent_by_id(agent_id)
        formatted_prompt = PromptFormatter.generate_prompt(
            user_input, context, role=role, mode=mode, response_format=response_format, agent_name=agent_info.name
        )

        print(f"🟢 Sending prompt to LLM: {formatted_prompt[:10]}...")
        try:
            response = await asyncio.to_thread(self.llm.generate, formatted_prompt)
            print(f"✅ Response received: {response[:10]}...")
        except Exception as e:
            print(f"⚠️ Error generating response: {e}")
            response = "I'm sorry, I encountered an error processing your request."
        print(f"💾 Storing interaction: User: {user_input[:100]} | Response: {response[:100]}")
        try:
            self.memory.store_interaction(agent_id, session_id, user_input, response.split('</think>')[-1])
        except Exception as e:
            print(f"⚠️ Error storing interaction: {e}")
        return response

    def register_plugin(self, plugin_name: str):
        """Dynamically loads a plugin to extend functionality."""
        self.plugin_loader.load_plugin(plugin_name)

    def add_event(self, event):
        """Adds an event to the queue for processing."""
        self.event_queue.put(event)

    def process_events(self):
        """Processes events from the queue in a separate thread."""
        while True:
            event = self.event_queue.get()
            print(f"💾 Processing event: {event}")
            self.event_queue.task_done()

    def run_async(self, coro):
        """Runs an async function safely inside a sync function."""
        try:
            return asyncio.run(coro)
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(coro)

    async def start(self):
        self.loop = asyncio.get_running_loop()
        if settings.browser:
            await start_api_server()
        await self.run_event_loop()

    async def run_event_loop(self):
        while True:
            user_input = await asyncio.to_thread(input, "User: ")
            if user_input.lower() in ["exit", "quit"]:
                print("Shutting down agent...")
                break
            response = await self.process_user_input(user_input, agent_id=1, session_id=1)
            print(f"Agent: {response}")


if __name__ == "__main__":
    agent = Agent()
    asyncio.run(agent.start())

