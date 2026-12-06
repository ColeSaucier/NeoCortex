import asyncio
from app.services.llm import generate_subtopic_summary

async def test():
    print("=== Testing Grok Connection ===")
    print("Calling generate_subtopic_summary...")
    
    result = await generate_subtopic_summary(
        parent_topic_name="Python Fundamentals",
        child_topic_name="Control Flow",
        child_topic_description="Loops, conditionals, and iteration patterns"
    )
    
    print("\n=== SUCCESS: Grok returned a summary ===\n")
    print(result.get("summary", "No summary returned"))
    print("\n=== Test completed successfully ===")

if __name__ == "__main__":
    asyncio.run(test())