import os
import torch
import threading
from transformers import AutoModelForCausalLM, AutoTokenizer
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)


def get_model_path():
    model_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        f"../../models/{settings.core_llm_model_name}"
    )
    if os.path.exists(model_path):
        return model_path
    else:
        raise FileNotFoundError(f"Model path is not a valid directory {model_path}")


class LLMEngine:
    _instance = None
    _lock = threading.Lock()
    model = None
    optimized = None

    def __new__(cls, model_name=get_model_path()):
        if cls._instance is None:
            with cls._lock:
                cls._instance = super(LLMEngine, cls).__new__(cls)
                cls._instance._initialize(model_name)
        return cls._instance

    def _initialize(self, model_name):
        """Load model with error handling."""
        try:
            self.device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
            logger.info(f"Loading model from: {model_name} on {self.device}")

            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                low_cpu_mem_usage=True
            ).to(self.device)

            logger.info(f"Model loaded successfully on {self.device}")

        except torch.cuda.OutOfMemoryError:
            logger.warning("CUDA out of memory! Falling back to CPU...")
            self.device = "cpu"
            try:
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float32,
                    low_cpu_mem_usage=True
                ).to(self.device)
                logger.info("Model loaded successfully on CPU")
            except Exception as e:
                logger.error(f"Failed to load model on CPU: {e}")
                raise RuntimeError(f"Failed to initialize LLM model: {e}")

        except FileNotFoundError as e:
            logger.error(f"Model files not found at {model_name}: {e}")
            raise FileNotFoundError(f"Model not found. Please ensure model files are in: {model_name}")

        except Exception as e:
            logger.error(f"Unexpected error loading model: {e}")
            raise RuntimeError(f"Failed to initialize LLM model: {e}")

    def generate(self, prompt, max_tokens=settings.MAX_TOKENS, temperature=settings.TEMPERATURE):
        """Generates a response based on user input with CUDA OOM handling."""
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            output = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                pad_token_id=self.tokenizer.eos_token_id
            )
            return self.tokenizer.decode(output[0], skip_special_tokens=True)

        except torch.cuda.OutOfMemoryError:
            logger.warning("CUDA out of memory during generation! Trying with reduced max_tokens...")
            torch.cuda.empty_cache()  # Clear CUDA cache
            try:
                # Retry with half the tokens
                reduced_tokens = max_tokens // 2
                inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
                output = self.model.generate(
                    **inputs,
                    max_new_tokens=reduced_tokens,
                    temperature=temperature,
                    pad_token_id=self.tokenizer.eos_token_id
                )
                return self.tokenizer.decode(output[0], skip_special_tokens=True) + "\n\n[Response truncated due to memory constraints]"
            except Exception as e:
                logger.error(f"Failed to generate even with reduced tokens: {e}")
                return "I'm sorry, I ran out of memory. Please try a shorter prompt or restart the application."

        except Exception as e:
            logger.error(f"Error during generation: {e}")
            return f"I encountered an error while generating a response: {str(e)}"

    def batch_generate(self, prompts, max_tokens=settings.MAX_TOKENS, temperature=settings.TEMPERATURE):
        """ Processes multiple prompts efficiently for multi-user interaction """
        try:
            inputs = self.tokenizer(prompts, return_tensors="pt", padding=True).to(self.device)
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                pad_token_id=self.tokenizer.eos_token_id
            )
            return [self.tokenizer.decode(output, skip_special_tokens=True) for output in outputs]
        except Exception as e:
            logger.error(f"Batch generation error: {e}")
            return ["Error generating response."] * len(prompts)

    def stream_generate(self, prompt, max_tokens=200, temperature=settings.TEMPERATURE):
        """ Streams AI response token by token for real-time output. """
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            output = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                pad_token_id=self.tokenizer.eos_token_id,
                do_sample=True,
                use_cache=True
            )

            decoded_text = self.tokenizer.batch_decode(
                output,
                skip_special_tokens=True
            )[0]

            for token in decoded_text.split():
                yield token + " "
        except Exception as e:
            logger.error(f"Streaming generation error: {e}")
            yield "⚠️ Error generating response."
