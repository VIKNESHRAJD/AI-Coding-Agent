
import requests


class LLMEngine:

    def __init__(self, model="qwen2.5-coder:3b"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def generate(self, prompt):

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        }

        try:
            response = requests.post(
                self.url,
                json=payload,
                timeout=300
            )

            response.raise_for_status()

            return response.json()["response"]

        except requests.RequestException as error:
            raise RuntimeError(
                f"LLM connection failed: {error}"
            ) from error
