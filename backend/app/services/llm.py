# app/services/llm.py  (full replacement)
import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

XAI_API_KEY = os.getenv("XAI_API_KEY")
if not XAI_API_KEY:
    raise ValueError("XAI_API_KEY not found in .env file")

XAI_BASE_URL = "https://api.x.ai/v1"
DEFAULT_MODEL = "grok-4"

# Prompt templates live in backend/app/prompts, next to this package
PROMPTS_DIR = str(Path(__file__).resolve().parents[1] / "prompts")

def load_prompt(filename: str) -> str:
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

# Load all your prompts
SUBTOPIC_SUMMARY_PROMPT = load_prompt("SubTopicQuery.txt")
EXTRACT_NODES_PROMPT = load_prompt("GenerateNodesQuery.txt")
PRINCIPLE_CONTENT_PROMPT = load_prompt("PrincipleQuery.txt")
CRYSTALLIZED_QUESTION_PROMPT = load_prompt("CrystalizedQuestionQuery.txt")
PROCEDURAL_QUESTION_PROMPT = load_prompt("ProceduralQuestionQuery.txt")
SCORE_PROMPT = load_prompt("ScorePromptQuery.txt")

async def call_grok(
    prompt: str,
    system: Optional[str] = None,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 2500,
    expect_json: bool = True
) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {XAI_API_KEY}",
        "Content-Type": "application/json"
    }

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    async with httpx.AsyncClient(timeout=180.0) as client:
        response = await client.post(
            f"{XAI_BASE_URL}/chat/completions",
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"].strip()

    if expect_json:
        if content.startswith("```json"):
            content = content.split("```json", 1)[1].split("```", 1)[0].strip()
        elif content.startswith("```"):
            content = content.split("```", 1)[1].split("```", 1)[0].strip()
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            print(f"⚠️ Grok returned invalid JSON:\n{content[:600]}")
            raise ValueError(f"Grok did not return valid JSON: {str(e)}")

    return {"content": content}


# ============================================================
# READY-TO-USE FUNCTIONS FOR YOUR PROMPTS
# ============================================================

async def generate_subtopic_summary(
    parent_topic_name: str,
    child_topic_name: str,
    child_topic_description: Optional[str] = None
) -> Dict[str, Any]:
    prompt = SUBTOPIC_SUMMARY_PROMPT.format(
        parent_topic_name=parent_topic_name,
        child_topic_name=child_topic_name,
        child_topic_description=child_topic_description or ""
    )
    return await call_grok(prompt, expect_json=True)


async def extract_nodes_from_summary(
    parent_topic_name: str,
    child_topic_name: str,
    summary: str
) -> Dict[str, Any]:
    prompt = EXTRACT_NODES_PROMPT.format(
        parent_topic_name=parent_topic_name,
        child_topic_name=child_topic_name,
        summary=summary
    )
    return await call_grok(prompt, expect_json=True)


async def generate_principle_content(
    parent_topic_name: str,
    principle_name: str,
    principle_description: str,
    category: str,
    rationale: str
) -> str:
    prompt = PRINCIPLE_CONTENT_PROMPT.format(
        parent_topic_name=parent_topic_name,
        principle_name=principle_name,
        principle_description=principle_description,
        category=category,
        rationale=rationale
    )
    result = await call_grok(prompt, expect_json=True)
    return result.get("principle_content", "")


async def generate_question(
    mode: str,
    parent_topic_name: str,
    child_topic_name: str,
    llm_summary: Optional[str] = None
) -> Dict[str, Any]:
    if mode == "crystallized":
        prompt = CRYSTALLIZED_QUESTION_PROMPT.format(
            parent_topic_name=parent_topic_name,
            child_topic_name=child_topic_name,
            llm_summary=llm_summary or ""
        )
    else:
        prompt = PROCEDURAL_QUESTION_PROMPT.format(
            parent_topic_name=parent_topic_name,
            child_topic_name=child_topic_name,
            llm_summary=llm_summary or ""
        )
    return await call_grok(prompt, expect_json=True)


async def score_user_response(
    mode: str,
    topic_name: str,
    child_topic_name: str,
    principle_name: str,
    question: str,
    user_response: str
) -> Dict[str, Any]:
    prompt = SCORE_PROMPT.format(
        mode=mode,
        topic_name=topic_name,
        child_topic_name=child_topic_name,
        principle_name=principle_name,
        question=question,
        user_response=user_response
    )
    return await call_grok(prompt, expect_json=True, temperature=0.3)