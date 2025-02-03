import faiss
import numpy as np
from transformers import AutoTokenizer


class MemoryStore:
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.index = faiss.IndexFlatL2(384)  # Vector storage
        self.embeddings = []  # To keep track of stored texts

    def store_interaction(self, user_input, response):
        """Stores user input and AI response separately."""
        user_entry = f"User: {user_input}"
        ai_entry = f"Agent: {response}"

        user_embedding=self._get_embedding(user_entry)
        self.index.add(np.array([user_embedding]))

        self.embeddings.append(user_entry)
        self.embeddings.append(ai_entry)

    def retrieve_relevant_context(self, query, top_k=3):
        """Retrieves past user messages only, ignoring AI responses."""
        query_embedding = self._get_embedding(query)
        _, indices = self.index.search(np.array([query_embedding]), top_k)

        # Only return user messages, excluding AI-generated content
        return [self.embeddings[i] for i in indices[0] if "User:" in self.embeddings[i]]

    def _get_embedding(self, text):
        """Encodes text into an embedding vector."""
        tokens = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True)
        return np.mean(tokens["input_ids"].numpy(), axis=1).flatten()
