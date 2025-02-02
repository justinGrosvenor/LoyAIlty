import asyncio


class TaskManager:
    def __init__(self):
        self.tasks = {}

    def register_task(self, command, handler):
        """Registers a new task with a command trigger."""
        self.tasks[command] = handler

    async def handle_task(self, user_input):
        """Checks if input matches a registered task and executes it."""
        command = user_input.split()[0]
        if command in self.tasks:
            return await self.tasks[command](user_input)
        return None  # No matching task found

    async def sample_task(self, user_input):
        """Example async task execution."""
        await asyncio.sleep(1)  # Simulate processing delay
        return f"Task executed for: {user_input}"
