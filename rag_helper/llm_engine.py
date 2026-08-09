GROQ_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]


class LLMEngine:
    def __init__(self, provider: str, model: str, api_key: str = "", temperature: float = 0.2):
        self.provider = provider
        self.model = model
        self.api_key = api_key or ""
        self.temperature = temperature
        self._client = None

    def _ensure_client(self):
        if self._client is not None:
            return
        if not self.api_key:
            raise RuntimeError("Groq API key is missing. Set it in the sidebar or .env.")
        from groq import Groq

        self._client = Groq(api_key=self.api_key)

    def generate(self, system: str, user: str) -> str:
        self._ensure_client()
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=self.temperature,
        )
        return resp.choices[0].message.content.strip()
