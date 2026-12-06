from fastapi import APIRouter
from app.models.session import NextResponse, SubmitResponse
from app.graph_client import Neo4jGraphClient
from app.services.trajectory import get_next_item

router = APIRouter()

# Lazy client (created only when first needed)
_client = None

def get_client() -> Neo4jGraphClient:
    global _client
    if _client is None:
        _client = Neo4jGraphClient()
    return _client


@router.post("/next", response_model=NextResponse)
async def get_next_session_item(user_id: str):
    client = get_client()          # ← Now created on first request, not at import time
    trajectory = await get_next_item(user_id)
    
    # ... rest of your function stays the same ...
    if trajectory["node_type"] == "ChildTopic":
        node = client.run_query(
            "MATCH (c:ChildTopic {name: $name}) RETURN c.summary as summary", 
            {"name": trajectory["node_name"]}
        )
        content = node[0]["summary"] if node else "No summary yet."
    else:
        content = f"Principle: {trajectory['node_name']}\n\n{trajectory.get('description', '')}"

    question = "Explain this principle and give two real-world examples."

    return NextResponse(
        mode=trajectory["mode"],
        node_type=trajectory["node_type"],
        node_name=trajectory["node_name"],
        content=content,
        question=question,
        category=trajectory["category"],
        plasticity_score=trajectory["plasticity_score"],
        session_id=trajectory["session_id"]
    )


@router.post("/submit")
async def submit_response(data: SubmitResponse):
    client = get_client()          # ← Use the lazy getter
    node_label = "ChildTopic" if data.node_type == "ChildTopic" else "Principle"
    
    client.record_user_interaction(
        user_id=data.user_id,
        node_id=data.node_name,
        node_label=node_label,
        score=data.score,
        latency=data.latency,
        confidence=data.confidence,
        like_dislike=data.like_dislike,
        easy_hard=data.easy_hard
    )

    if data.score is not None:
        client.update_review_interval_after_response(
            user_id=data.user_id,
            node_id=data.node_name,
            score=data.score
        )

    return {"status": "success", "next_review_updated": True}