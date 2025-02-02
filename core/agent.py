import asyncio
import threading
from queue import Queue
from core.task_manager import TaskManager
from core.plugin_loader import PluginLoader
from core.llm.deepseek_engine import DeepSeekEngine
from interfaces.api import start_api_server


class Agent:
    def __init__(self):
        self.task_manager = TaskManager()
        self.plugin_loader = PluginLoader()
        self.llm = DeepSeekEngine()
        self.event_queue = Queue()

        threading.Thread(
            target=self.process_events,
            daemon=True
        ).start()

    async def process_user_input(self, user_input: str):
        """Handles user input and streams AI responses."""
        response = self.llm.generate(user_input)
        yield response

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

    def start(self):
        """Starts the agent and listens for user commands."""
        print("LoyAIlty Agent is running. Type a command or message.")

        # Start API server in a separate thread
        threading.Thread(target=start_api_server, daemon=True).start()

        while True:
            user_input = input("User: ")
            if user_input.lower() in ["exit", "quit"]:
                print("Shutting down agent...")
                break
            response = asyncio.run(self.process_user_input(user_input))
            print(f"Agent: {response}")


if __name__ == "__main__":
    agent = Agent()
    agent.start()
