import os
import json
import re
from typing import Optional

from app.models import ValidationResult
from config.settings import get_settings

# Attempt safe import of LangChain
try:
    from langchain.chat_models import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    LANGCHAIN_AVAILABLE = True
except Exception:
    LANGCHAIN_AVAILABLE = False


class QuestionValidator:
    def __init__(self):
        # Load settings safely
        try:
            self.settings = get_settings()
        except Exception:
            self.settings = None

        self.use_llm = False

        # Initialize LLM if environment is valid
        if LANGCHAIN_AVAILABLE and self.settings and self.settings.openai_api_key:
            try:
                self.llm = ChatOpenAI(
                    model=self.settings.openai_model,
                    openai_api_key=self.settings.openai_api_key,
                    temperature=0.0
                )

                self.validation_prompt = ChatPromptTemplate.from_messages([
                    ("system", "You check if the input is a mathematical question."),
                    ("user",
                     "Return ONLY JSON: {\"is_valid\": true|false, \"reason\": \"short reason\"}"),
                    ("user", "{question}")
                ])

                self.use_llm = True

            except Exception:
                self.use_llm = False

    # -------------------------------
    # Heuristic (offline) validator
    # -------------------------------
    def _heuristic_validate(self, question: str) -> ValidationResult:
        q = question.strip().lower()

        if not q:
            return ValidationResult(is_valid=False, reason="Empty input.")

        math_keywords = [
            "solve", "derivative", "integral", "limit", "differentiate",
            "integrate", "simplify", "factor", "equation", "roots",
            "matrix", "vector", "probability", "log", "sin", "cos", "tan",
            "d/dx", "dx", "sigma", "∑"
        ]

        if any(k in q for k in math_keywords):
            return ValidationResult(is_valid=True, reason="Contains mathematical keywords.")

        if re.search(r"[0-9=+\-*/^()]", q):
            return ValidationResult(is_valid=True, reason="Contains mathematical symbols.")

        return ValidationResult(is_valid=False, reason="Does not appear to be a math question.")

    # -------------------------------
    # Main validator
    # -------------------------------
    def validate(self, question: str) -> ValidationResult:
        # Offline fallback if LLM is not usable
        if not self.use_llm:
            return self._heuristic_validate(question)

        # Try LLM-based validation
        try:
            chain = self.validation_prompt | self.llm
            response = chain.invoke({"question": question})

            content = getattr(response, "content", None) or str(response)
            content = content.strip()

            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]

            result = json.loads(content)

            return ValidationResult(
                is_valid=bool(result.get("is_valid", False)),
                reason=str(result.get("reason", "No reason provided"))
            )

        except Exception as e:
            fallback = self._heuristic_validate(question)
            fallback.reason += f" (LLM failed: {e})"
            return fallback
