import asyncio
import threading
from queue import Queue
from core.task_manager import TaskManager
from core.plugin_loader import PluginLoader
from core.llm.deepseek_engine import DeepSeekEngine
from core.memory import MemoryStore
from interfaces.api import start_api_server


class Agent:
    def __init__(self):
        self.task_manager = TaskManager()
        self.plugin_loader = PluginLoader()
        self.llm = DeepSeekEngine()
        self.memory = MemoryStore()
        self.event_queue = Queue()

        threading.Thread(
            target=self.process_events,
            daemon=True
        ).start()

    async def process_user_input(self, user_input: str):
        """Retrieves past messages, ensuring AI has access to its own responses."""
        print(f"📥 Received user input: {user_input}")

        context = self.memory.retrieve_relevant_context(user_input)
        full_prompt = "\n".join(context) + f"\nUser: {user_input}\nAgent:"

        try:
            response = await asyncio.to_thread(self.llm.generate, full_prompt)
            print(f"🤖 AI response generated: {response[:100]}...")
            self.memory.store_interaction(user_input, response)
            return response
        except Exception as e:
            print(f"⚠️ Error in AI response generation: {e}")
            return "Sorry, an error occurred while processing your request."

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
