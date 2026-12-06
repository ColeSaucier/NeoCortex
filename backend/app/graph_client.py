# graph_client.py
import os
from pathlib import Path
from neo4j import GraphDatabase, Driver, Session
from typing import Optional, Dict, Any, List
from datetime import datetime
# Auto-load backend/.env if python-dotenv is installed
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except ImportError:
    pass

print(f"DEBUG cwd: {os.getcwd()}")
print(f"DEBUG NEO4J_URI: {os.getenv('NEO4J_URI')}")
print(f"DEBUG NEO4J_USERNAME: {os.getenv('NEO4J_USERNAME')}")
print(f"DEBUG NEO4J_PASSWORD length: {len(os.getenv('NEO4J_PASSWORD', ''))}")

class Neo4jGraphClient:
    def __init__(self, uri: Optional[str] = None, username: Optional[str] = None, password: Optional[str] = None):
        self.uri = uri or os.getenv("NEO4J_URI")
        self.username = username or os.getenv("NEO4J_USERNAME")
        self.password = password or os.getenv("NEO4J_PASSWORD")
        
        if not self.password:
            raise ValueError("NEO4J_PASSWORD environment variable is required")
        
        self.driver = GraphDatabase.driver(self.uri, auth=(self.username, self.password))
        self._verify_connection()
        self._create_indexes()

    def _verify_connection(self):
        with self.driver.session() as session:
            result = session.run("RETURN 1 AS connected")
            print("✅ Neo4j connection verified — neocortex online.")

    def _create_indexes(self):
        """Create performance indexes for trajectory and consolidation queries"""
        with self.driver.session() as session:
            session.run("CREATE INDEX idx_next_review_due IF NOT EXISTS FOR ()-[r:INTERACTS_WITH]-() ON (r.next_review_due)")
            session.run("CREATE INDEX idx_consolidation_score IF NOT EXISTS FOR ()-[r:INTERACTS_WITH]-() ON (r.consolidation_score)")
            session.run("CREATE INDEX idx_last_interacted IF NOT EXISTS FOR ()-[r:INTERACTS_WITH]-() ON (r.last_interacted_at)")
        print("✅ Indexes created for spaced repetition & consolidation")

    def close(self):
        self.driver.close()

    # ====================== CORE CREATION ======================
    def create_topic(self, name: str, domain: str = "General", track: str = "both",
                     description: Optional[str] = None, embedding: Optional[list] = None) -> Dict:
        query = """
        MERGE (t:Topic {name: $name})
        SET t.domain = $domain,
            t.track = $track,
            t.description = $description,
            t.embedding = $embedding,
            t.created_at = datetime()
        RETURN t
        """
        with self.driver.session() as session:
            result = session.run(query, name=name, domain=domain, track=track,
                               description=description, embedding=embedding)
            return result.single()["t"]

    def create_child_topic(self, parent_topic_name: str, name: str,
                           description: Optional[str] = None, summary: Optional[str] = None,
                           embedding: Optional[list] = None) -> Dict:
        """Create ChildTopic with optional rich summary"""
        query = """
        MATCH (t:Topic {name: $parent_topic_name})
        MERGE (c:ChildTopic {name: $name})
        SET c.description = $description,
            c.summary = $summary,
            c.embedding = $embedding,
            c.created_at = datetime(),
            c.last_generated_at = datetime()
        MERGE (t)-[:HAS_CHILD]->(c)
        RETURN c, t.name AS parent
        """
        with self.driver.session() as session:
            result = session.run(query, parent_topic_name=parent_topic_name, name=name,
                               description=description, summary=summary, embedding=embedding)
            record = result.single()
            return {"child": record["c"], "parent": record["parent"]}

    def create_principle(self, parent_child_topic_name: str, name: str,
                         principle_type: str = "crystallized",
                         description: Optional[str] = None, embedding: Optional[list] = None) -> Dict:
        query = """
        MATCH (c:ChildTopic {name: $parent_child_topic_name})
        MERGE (p:Principle {name: $name})
        SET p.type = $principle_type,
            p.description = $description,
            p.embedding = $embedding,
            p.created_at = datetime()
        MERGE (c)-[:HAS_PRINCIPLE]->(p)
        RETURN p, c.name AS parent_child
        """
        with self.driver.session() as session:
            result = session.run(query, parent_child_topic_name=parent_child_topic_name,
                               name=name, principle_type=principle_type,
                               description=description, embedding=embedding)
            record = result.single()
            return {"principle": record["p"], "parent_child": record["parent_child"]}

    # ====================== CONTENT GENERATION HELPERS ======================
    def store_child_topic_summary(self, parent_topic_name: str, child_topic_name: str, summary: str):
        """Store rich textbook summary on ChildTopic (from Prompt #1)"""
        query = """
        MATCH (c:ChildTopic {name: $child_topic_name})
        SET c.summary = $summary,
            c.last_generated_at = datetime()
        RETURN c
        """
        with self.driver.session() as session:
            session.run(query, child_topic_name=child_topic_name, summary=summary)

    # ====================== SPACED REPETITION & CONSOLIDATION ======================
    def record_user_interaction(self, user_id: str, node_id: str, node_label: str,
                                score: float, latency: float, confidence: Optional[float] = None,
                                like_dislike: Optional[str] = None, easy_hard: Optional[str] = None) -> None:
        """Record interaction + initialize/update spaced repetition fields"""
        query = """
        MATCH (u:User {id: $user_id})
        MATCH (n) WHERE id(n) = $node_id AND labels(n)[0] = $node_label
        MERGE (u)-[r:INTERACTS_WITH]->(n)
        SET r.last_interacted_at = datetime(),
            r.score = $score,
            r.latency = $latency,
            r.confidence = $confidence,
            r.like_dislike = $like_dislike,
            r.easy_hard = $easy_hard,
            r.last_reviewed_at = coalesce(r.last_reviewed_at, datetime()),
            r.review_interval_days = coalesce(r.review_interval_days, 1.0),
            r.retrieval_count = coalesce(r.retrieval_count, 0) + 1,
            r.consolidation_score = coalesce(r.consolidation_score, $score),
            r.next_review_due = datetime() + duration({days: coalesce(r.review_interval_days, 1.0)})
        """
        params = {
            "user_id": user_id, "node_id": node_id, "node_label": node_label,
            "score": score, "latency": latency, "confidence": confidence,
            "like_dislike": like_dislike, "easy_hard": easy_hard
        }
        with self.driver.session() as session:
            session.run(query, params)

    def update_review_interval_after_response(self, user_id: str, node_id: str, score: float):
        """Update spaced repetition after a consolidation/review response"""
        query = """
        MATCH (u:User {id: $user_id})-[r:INTERACTS_WITH]->(n)
        WHERE id(n) = $node_id
        SET r.last_reviewed_at = datetime(),
            r.review_interval_days = CASE 
                WHEN $score >= 0.75 THEN r.review_interval_days * 2.0 
                ELSE r.review_interval_days * 0.5 
            END,
            r.consolidation_score = (coalesce(r.consolidation_score, 0) * 0.7 + $score * 0.3),
            r.next_review_due = datetime() + duration({days: r.review_interval_days})
        """
        with self.driver.session() as session:
            session.run(query, user_id=user_id, node_id=node_id, score=score)

    def get_consolidation_candidates(self, user_id: str, limit: int = 8) -> List[Dict]:
        """Return items ready for spaced repetition / consolidation mode"""
        query = """
        MATCH (u:User {id: $user_id})-[r:INTERACTS_WITH]->(n)
        WHERE r.next_review_due <= datetime() OR r.consolidation_score < 0.7
        RETURN n, r, labels(n)[0] AS node_type
        ORDER BY r.next_review_due ASC, r.consolidation_score ASC
        LIMIT $limit
        """
        with self.driver.session() as session:
            result = session.run(query, user_id=user_id, limit=limit)
            return [record.data() for record in result]

    # ====================== UTILITY ======================
    def run_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> list:
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]

    def get_hierarchy(self, topic_name: str) -> Dict:
        query = """
        MATCH (t:Topic {name: $topic_name})
        OPTIONAL MATCH (t)-[:HAS_CHILD]->(c:ChildTopic)
        OPTIONAL MATCH (c)-[:HAS_PRINCIPLE]->(p:Principle)
        RETURN t, collect(c) AS child_topics, collect(p) AS principles
        """
        with self.driver.session() as session:
            result = session.run(query, topic_name=topic_name)
            return result.single().data()

# ====================== EXAMPLE USAGE ======================
if __name__ == "__main__":
    client = Neo4jGraphClient()
    
    # 1. Create top-level Topic
    topic = client.create_topic(
        name="Python Fundamentals",
        domain="Programming",
        track="both",
        description="Core Python syntax and mental models"
    )
    print("✅ Topic created:", topic["name"])

    # 2. Create ChildTopic under it
    child = client.create_child_topic(
        parent_topic_name="Python Fundamentals",
        name="Control Flow",
        description="Loops, conditionals, and iteration patterns"
    )
    print("✅ ChildTopic created under:", child["parent"])

    # 3. Create Principles under the ChildTopic
    principle1 = client.create_principle(
        parent_child_topic_name="Control Flow",
        name="For-Loop Iteration Principle",
        principle_type="crystallized",
        description="Repeating actions with known bounds"
    )
    print("✅ Crystallized Principle created under:", principle1["parent_child"])

    principle2 = client.create_principle(
        parent_child_topic_name="Control Flow",
        name="Debugging Loop Edge Cases",
        principle_type="procedural",
        description="Identifying off-by-one and infinite-loop failures"
    )
    print("✅ Procedural Principle created under:", principle2["parent_child"])

    client.close()