import asyncio
import threading
from queue import Queue
from core.task_manager import TaskManager
from core.plugin_loader import PluginLoader
from core.llm.deepseek_engine import DeepSeekEngine
from core.memory import MemoryStore
from interfaces.api import start_api_server
from core.prompt_formatter import PromptFormatter
from core.db.database import get_or_create_session


class Agent:
    def __init__(self):
        self.task_manager = TaskManager()
        self.plugin_loader = PluginLoader()
        self.llm = DeepSeekEngine()
        self.memory = MemoryStore()
        self.event_queue = Queue()

    async def process_user_input(
            self,
            user_input: str,
            agent_id: int,
            session_id: int,
            role="default",
            mode="chat",
            response_format="text"
    ):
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
        context = self.memory.retrieve_relevant_context(agent_id=agent_id, role=role, top_k=5)

        formatted_prompt = PromptFormatter.generate_prompt(
            user_input, context, role=role, mode=mode, response_format=response_format
        )

        session_id = get_or_create_session(agent_id)
        response = self.llm.generate(formatted_prompt)
        self.memory.store_interaction(agent_id, session_id, user_input, response)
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
            print(f"Processing event: {event}")
            self.event_queue.task_done()

    def run_async(self, coro):
        """Runs an async function safely inside a sync function."""
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(coro)

    def start(self):
        """Starts the agent and listens for user commands."""
        print("LoyAIlty Agent is running. Type a command or message.")
        asyncio.create_task(start_api_server())

        while True:
            user_input = input("User: ")
            if user_input.lower() in ["exit", "quit"]:
                print("Shutting down agent...")
                break
            response = self.run_async(self.process_user_input(user_input))
            print(f"Agent: {response}")


if __name__ == "__main__":
    agent = Agent()
    agent.start()
