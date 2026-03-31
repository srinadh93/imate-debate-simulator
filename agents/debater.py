import os
from typing import List

import requests


class DebaterAgent:
    def __init__(self, country: str, model: str, ollama_url: str):
        self.country = country
        self.model = model
        self.ollama_url = ollama_url.rstrip("/")

    def build_prompt(self, topic: str, history: List[dict], relevant_points: List[str]) -> str:
        history_text = "\n".join([f"{m['agent']}: {m['message']}" for m in history])
        lines = [
            f"You are the debate representative for {self.country}.",
            f"You are debating the topic: {topic}.",
            "Here is the debate history so far:\n" + (history_text or "(none)"),
            "Your response must be based on your country's official policy points:",
            "\n".join([f"- {p}" for p in relevant_points]) if relevant_points else "(No recent policy snippets available).",
            "Your response must be a single paragraph. Conclude your response by stating your stance as 'supportive', 'opposed', or 'neutral'.",
            "Do not exceed 250 words."
        ]
        return "\n\n".join(lines)

    def call_ollama(self, prompt: str, timeout: int = 30) -> str:
        endpoint = f"{self.ollama_url}/v1/completions"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "max_tokens": 250,
            "temperature": 0.7,
            "stop": None
        }
        try:
            resp = requests.post(endpoint, json=payload, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            # Ollama returns text in `result` or `text` fields depending on version
            if "text" in data:
                return data["text"].strip()
            if "result" in data:
                return data["result"].strip()
            if isinstance(data, dict) and "completion" in data:
                return data["completion"].strip()
            return ""  # fallback if no usable field
        except Exception as exc:
            return f"[Ollama error: {exc}]"

    def respond(self, topic: str, history: List[dict], relevant_points: List[str], timeout: int = 30) -> str:
        prompt = self.build_prompt(topic, history, relevant_points)
        answer = self.call_ollama(prompt, timeout=timeout)
        if not answer or answer.startswith("[Ollama error"):
            # fallback deterministic response to avoid blocking the debate flow
            stance = "supportive"
            answer = (
                f"As {self.country}, we support strong climate action based on national policy and international cooperation. "
                f"We emphasize balancing economic resilience and emissions reduction. stance: {stance}"
            )
        return answer
