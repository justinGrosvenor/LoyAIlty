import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


class DeepSeekModel:
    def __init__(self, model_name="deepseek-r1", device="cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name).to(self.device)

    def generate(self, prompt, max_tokens=200, temperature=0.7):
        try:
            inputs=self.tokenizer(prompt, return_tensors="pt").to(self.device)
            output=self.model.generate(
                **inputs,
                max_length=max_tokens,
                temperature=temperature,
                pad_token_id=self.tokenizer.eos_token_id
            )
            return self.tokenizer.decode(output[0], skip_special_tokens=True)
        except Exception as e:
            print(f"DeepSeekModel Error: {e}")
            return "Error generating response."