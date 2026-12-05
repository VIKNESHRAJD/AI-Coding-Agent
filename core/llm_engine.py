
import json
import time
import requests

from pydantic import ValidationError

from core.config import Config
from core.logger import get_logger


class LLMEngine:

    def __init__(self, model=None):

        self.model = model or Config.MODEL

        self.url = (
            Config.OLLAMA_URL.rstrip("/")
            + "/api/generate"
        )

        self.logger = get_logger("LLMEngine")

        self.history = []

    def generate(self, prompt, system="", schema=None):

        payload = {
            "model": self.model,
            "system": system,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": Config.TEMPERATURE,
                "num_ctx": Config.CONTEXT_SIZE
            }
        }

        if schema is not None:
            payload["format"] = schema

        start = time.perf_counter()

        self.logger.info("Request started")

        try:

            response = requests.post(
                self.url,
                json=payload,
                timeout=Config.TIMEOUT
            )

            response.raise_for_status()

            result = response.json()["response"]

            if not isinstance(result, str):
                raise ValueError("Invalid LLM response")

            duration = time.perf_counter() - start

            self.logger.info(
                "Response received in %.2f seconds",
                duration
            )

            return result

        except (
            requests.RequestException,
            ValueError,
            KeyError
        ) as error:

            self.logger.error(
                "LLM request failed: %s",
                type(error).__name__
            )

            raise RuntimeError(
                "LLM request failed: "
                + type(error).__name__
            ) from error

    def generate_structured(
        self, prompt, schema, system=""
    ):

        json_schema = schema.model_json_schema()

        error_feedback = ""

        history_text = json.dumps(
            self.history[-Config.MAX_HISTORY:],
            ensure_ascii=False
        )

        for attempt in range(
            1, Config.MAX_RETRIES + 1
        ):

            structured_prompt = f"""
Previous validated conversation:
{history_text}

Current user task:
{prompt}

Required JSON schema:
{json.dumps(json_schema)}

Validation feedback:
{error_feedback}

Return valid JSON matching the schema.
"""

            try:

                result = self.generate(
                    prompt=structured_prompt,
                    system=system,
                    schema=json_schema
                )

                validated = schema.model_validate_json(
                    result
                )

                self.history.append({
                    "task": prompt,
                    "response": validated.model_dump()
                })

                self.history = self.history[
                    -Config.MAX_HISTORY:
                ]

                self.logger.info(
                    "Validation successful on attempt %s",
                    attempt
                )

                return validated

            except (
                RuntimeError,
                ValidationError
            ) as error:

                error_feedback = str(error)[:1000]

                self.logger.warning(
                    "Attempt %s failed: %s",
                    attempt,
                    type(error).__name__
                )

                if attempt < Config.MAX_RETRIES:
                    time.sleep(1)

        raise RuntimeError(
            "Unable to generate a valid structured "
            "response after "
            f"{Config.MAX_RETRIES} attempts."
        )

    def clear_history(self):

        self.history.clear()

        self.logger.info("Conversation history cleared")
