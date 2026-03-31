import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List

from core.rag_service import RAGService
from agents.debater import DebaterAgent


def get_env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


app = FastAPI(title="Climate Policy Debate Simulator")
app.mount("/static", StaticFiles(directory="static"), name="static")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_service = RAGService(policies_path="data/policies")
agent_countries = ["USA", "EU", "China"]
agents = {}

ollama_url = get_env("OLLAMA_URL", "http://localhost:11434")
model = get_env("OLLAMA_MODEL", "1lama3:8b")
for country in agent_countries:
    agents[country] = DebaterAgent(country=country, ollama_url=ollama_url, model=model)


class DebateRequest(BaseModel):
    topic: str
    rounds: int = 1


class Message(BaseModel):
    agent: str
    message: str


@app.on_event("startup")
async def startup_event():
    try:
        rag_service.load_policies()
    except Exception as exc:
        raise RuntimeError(f"Unable to load policy documents: {exc}")

    ollama_url = get_env("OLLAMA_URL", "http://localhost:11434")
    model = get_env("OLLAMA_MODEL", "1lama3:8b")

    for country in agent_countries:
        agents[country] = DebaterAgent(country=country, ollama_url=ollama_url, model=model)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/policies/{country}")
async def get_policy(country: str):
    policy = rag_service.get_policy(country)
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@app.post("/debate/start")
async def start_debate(request: DebateRequest):
    if not request.topic.strip():
        raise HTTPException(status_code=400, detail="Topic is required")
    if request.rounds < 1 or request.rounds > 10:
        raise HTTPException(status_code=400, detail="Rounds must be between 1 and 10")

    history: List[dict] = []

    for round_idx in range(1, request.rounds + 1):
        for country in agent_countries:
            policy = rag_service.get_policy(country)
            if policy is None:
                continue

            relevant = rag_service.retrieve_relevant(country, request.topic, history, limit=4)
            agent = agents[country]
            answer = agent.respond(topic=request.topic, history=history, relevant_points=relevant,
                                   timeout=int(get_env("OLLAMA_TIMEOUT", "30")))

            if not answer:
                answer = f"{country} is unable to produce a response at this time. stance: neutral"

            history_entry = {"agent": country, "message": answer}
            history.append(history_entry)

    return {
        "topic": request.topic,
        "rounds": request.rounds,
        "transcript": history,
    }
