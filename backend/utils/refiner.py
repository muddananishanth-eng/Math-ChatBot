import json
import re
from app.models import RefinementResult
from config.settings import get_settings

try:
    from langchain.chat_models import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    LANGCHAIN = True
except Exception:
    LANGCHAIN = False

class QuestionRefiner:
    def __init__(self):
        try:
            self.settings = get_settings()
        except Exception:
            self.settings = None

        self.use_llm = False

        if LANGCHAIN and self.settings and self.settings.openai_api_key:
            try:
                self.llm = ChatOpenAI(
                    model=self.settings.openai_model,
                    openai_api_key=self.settings.openai_api_key,
                    temperature=0.0
                )
                self.prompt = ChatPromptTemplate.from_messages([
                    ("system", "Refine the math question clearly."),
                    ("user",
                     "Return JSON only: {\"refined_question\": \"...\", \"improvements\": [\"...\"]}"),
                    ("user", "{question}")
                ])
                self.use_llm = True
            except Exception:
                self.use_llm = False

    def _simple(self, question: str) -> RefinementResult:
        q = question.strip()
        q = re.sub(r"\s+", " ", q)
        q = q.rstrip(".?")
        return RefinementResult(
            refined_question=q,
            improvements=["Basic cleanup applied."]
        )

    def refine(self, question: str) -> RefinementResult:
        if not self.use_llm:
            return self._simple(question)

        try:
            chain = self.prompt | self.llm
            resp = chain.invoke({"question": question})
            content = getattr(resp, "content", None) or str(resp)
            content = content.strip()

            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]

            data = json.loads(content)

            return RefinementResult(
                refined_question=data.get("refined_question", question),
                improvements=data.get("improvements", ["No improvements provided"])
            )

        except Exception as e:
            fallback = self._simple(question)
            fallback.improvements.append(f"LLM refine failed: {e}")
            return fallback
