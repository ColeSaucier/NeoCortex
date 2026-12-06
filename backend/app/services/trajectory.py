from typing import Dict

async def get_next_item(user_id: str) -> Dict:
    """Trajectory engine — assumes it's already computed"""
    # TODO: Replace with real XGB call when ready
    return {
        "mode": "learning",
        "node_type": "Principle",
        "node_name": "For-Loop Iteration Principle",
        "category": "procedural",
        "plasticity_score": 0.82,
        "session_id": "sess-abc123"
    }