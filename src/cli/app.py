import asyncio
import uuid

from pydantic_ai.messages import ModelRequest, ModelResponse

from src.agent.handler import AgentHandler


async def repl():
    handler = AgentHandler()
    session_id = uuid.uuid4().hex[:8]

    print("30X Agent — CLI REPL")
    print(f"Session: {session_id}")
    print("Commands: /history, /clear, /exit\n")

    while True:
        try:
            query = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not query:
            continue

        if query == "/exit":
            break
        elif query == "/history":
            history = handler.memory.get(session_id)
            if not history:
                print("  (empty)")
            else:
                for msg in history:
                    role = "You" if isinstance(msg, ModelRequest) else "Agent"
                    text = " ".join(
                        p.content
                        for p in msg.parts
                        if hasattr(p, "content") and p.content
                    )
                    print(f"  [{role}] {text}")
            continue
        elif query == "/clear":
            handler.memory.clear(session_id)
            print("  History cleared.")
            continue

        print()
        result = await handler.run_verbose(query, session_id)
        print(f"\n{result.answer}")

        if result.citations:
            print("\nReferencias:")
            for i, c in enumerate(result.citations, 1):
                print(f"  {i}. {c.file}: {c.quote}")

        print()


if __name__ == "__main__":
    asyncio.run(repl())
