import json
import os
from typing import Dict, List, Optional

from pydantic import BaseModel


class Policy(BaseModel):
    country: str
    key_positions: List[str]
    red_lines: List[str]


class RAGService:
    def __init__(self, policies_path: str = "data/policies"):
        self.policies_path = policies_path
        self.policies: Dict[str, Policy] = {}
        self.load_policies()

    def load_policies(self) -> None:
        if not os.path.isdir(self.policies_path):
            raise FileNotFoundError(f"Policy path not found: {self.policies_path}")

        for filename in os.listdir(self.policies_path):
            if filename.endswith(".json"):
                fullpath = os.path.join(self.policies_path, filename)
                try:
                    with open(fullpath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    policy = Policy(**data)
                    self.policies[policy.country.lower()] = policy
                except Exception as exc:
                    raise RuntimeError(f"Failed to load policy file {fullpath}: {exc}")

    def get_policy(self, country: str) -> Optional[Policy]:
        return self.policies.get(country.lower())

    def retrieve_relevant(self, country: str, topic: str, history: List[Dict[str, str]] = None, limit: int = 4) -> List[str]:
        policy = self.get_policy(country)
        if policy is None:
            return []

        candidates = policy.key_positions + policy.red_lines
        if not candidates:
            return []

        query = (topic or "").lower()
        scored = []

        for idx, point in enumerate(candidates):
            score = 0
            point_lower = point.lower()
            if query and query in point_lower:
                score += 10
            if any(k in point_lower for k in ["renewable", "emission", "trade", "binding", "carbon"]):
                score += 1
            scored.append((score, idx, point))

        scored.sort(key=lambda x: (-x[0], x[1]))
        selected = [point for _, _, point in scored[:limit]]

        if not selected:
            selected = candidates[:limit]

        return selected
