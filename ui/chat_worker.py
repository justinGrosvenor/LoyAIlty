from PyQt6.QtCore import QThread, pyqtSignal
import asyncio


def get_agent():
    from core.agent import Agent
    return Agent()


class ChatWorker(QThread):
    response_received = pyqtSignal(str)

    def __init__(self, user_input):
        super().__init__()
        self.user_input = user_input
        self.agent = get_agent()

    def run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        async def stream_response():
            try:
                response = await self.agent.process_user_input(self.user_input)
                print(f"✅ Response generated: {response[:100]}...")
                self.response_received.emit(response)
            except Exception as e:
                print(f"⚠️ Error in stream_response: {e}")
            finally:
                loop.stop()

        try:
            loop.run_until_complete(stream_response())
        except Exception as e:
            print(f"🚨 Critical failure in event loop: {e}")
        finally:
            loop.close()
            print("🛑 ChatWorker completed execution.")
