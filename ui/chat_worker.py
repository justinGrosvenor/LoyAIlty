from PyQt6.QtCore import QThread, pyqtSignal
import asyncio
from core.agent import Agent


class ChatWorker(QThread):
    response_received = pyqtSignal(str)

    def __init__(self, user_input, agent_id, role="default", session_id=None, agent=None):
        super().__init__()
        self.user_input = user_input
        self.agent_id = agent_id
        self.role = role
        self.session_id = session_id
        self.agent = agent

    def run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        async def stream_response():
            try:
                response = await self.agent.process_user_input(
                    self.user_input,
                    agent_id=self.agent_id,
                    role=self.role,
                    session_id=self.session_id
                )
                print(f"✅ Response generated: {response[:100]}...")
                self.response_received.emit(response)
            except Exception as err:
                print(f"⚠️ Error in stream_response: {err}")
            finally:
                loop.stop()

        try:
            loop.run_until_complete(stream_response())
        except Exception as e:
            print(f"🚨 Critical failure in event loop: {e}")
        finally:
            loop.close()
            print("🛑 ChatWorker completed execution.")
