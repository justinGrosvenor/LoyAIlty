from core.llm.deepseek_model import DeepSeekModel
from llm.embedding import MemoryStore


class DeepSeekEngine:
    def __init__(self):
        self.db = Database()
        self.memory = MemoryStore()  # Initializes memory storage
        self.model = DeepSeekModel(model_name="deepseek-r1", device="cuda")  # Load model locally

    def generate_response(self, user_input):
        try:
            context = self.memory.retrieve_relevant_context(user_input)
            ai_response = self.model.generate(
                prompt=f"You are a helpful AI assistant. Context: {context} {user_input}",
                max_tokens=200,
                temperature=0.7
            )
            self.db.save_chat_message(user_input, ai_response)
            self.memory.store_interaction(user_input, ai_response)  # Store response in memory
            return ai_response
        except Exception as e:
            print(f"DeepSeekEngine Error: {e}")
            return "I'm sorry, I encountered an error processing your request."

    def get_chat_history(self, limit=50):
        return self.db.get_chat_history(limit)

    def chat_interface(self, user_input):
        """ Entry point for UI to interact with the chatbot """
        response = self.generate_response(user_input)
        return {"user": user_input, "bot": response, "history": self.get_chat_history(limit=10)}