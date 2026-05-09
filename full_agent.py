import os
import json
from dotenv import load_dotenv
from groq import Groq
from tools import TOOLS, TOOL_SCHEMAS

# Load your API key from .env file
load_dotenv()

# Connect to Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── THE AGENT CLASS ──────────────────────────────────────

class Agent:
    def __init__(self):
        # This is the agent's memory — grows as conversation continues
        self.messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful AI agent. "
                    "You have tools available to calculate, "
                    "check the time, and remember facts. "
                    "Use them whenever needed. "
                    "Think step by step before answering."
                )
            }
        ]

    def chat(self, user_input: str) -> str:
        print(f"\n👤 You: {user_input}")

        # Add user message to memory
        self.messages.append({
            "role": "user",
            "content": user_input
        })

        # Safety limit — max 10 steps per response
        for step in range(10):

            # ── Ask the LLM what to do next ──
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=self.messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto"
            )

            msg = response.choices[0].message

            # Save what the LLM said into memory
            self.messages.append(msg)

            # ── Case 1: LLM wants to use a tool ──
            if msg.tool_calls:
                for tool_call in msg.tool_calls:
                    name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)

                    print(f"🔧 Using tool: {name}({args})")

                    # Run the actual Python function
                    result = TOOLS[name](**args) if args else TOOLS[name]()

                    print(f"📊 Result: {result}")

                    # Feed the result back to the LLM
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result)
                    })
                # Loop again so LLM can continue
                continue

            # ── Case 2: LLM gave final answer — stop ──
            else:
                print(f"\n🤖 Agent: {msg.content}")
                return msg.content

        return "Max steps reached."


# ── RUN THE AGENT ────────────────────────────────────────

if __name__ == "__main__":
    agent = Agent()

    print("=" * 40)
    print("   AI Agent Ready! Type 'quit' to exit")
    print("=" * 40)

    while True:
        user_input = input("\nYou: ").strip()

        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        if user_input:
            agent.chat(user_input)