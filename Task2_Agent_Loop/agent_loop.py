import sys
from pathlib import Path

# Connect Task 1 Tool Registry
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from Task1_Tool_Registry.tool_registry import execute_tool


# ==========================================
# TASK 2: AGENT LOOP
# ==========================================

MAX_ITERATIONS = 8
TOKEN_BUDGET = 2000


# ==========================================
# MOCK LLM
# ==========================================

class MockLLM:

    def __init__(self, scenario="success"):
        self.scenario = scenario
        self.calls = 0

    def __call__(self, messages):

        self.calls += 1

        # Successful task
        if self.scenario == "success":

            if self.calls == 1:
                return {
                    "type": "action",
                    "thought": "I need to find Zoho's employee count.",
                    "tool": "search_company",
                    "args": {"name": "Zoho"}
                }

            elif self.calls == 2:
                return {
                    "type": "action",
                    "thought": "Zoho has 18000 employees. Now I will calculate 15%.",
                    "tool": "calculate",
                    "args": {"expression": "18000*0.15"}
                }

            else:
                return {
                    "type": "final",
                    "thought": "The calculation is complete.",
                    "answer": "15% of Zoho's employees is 2700."
                }

        # Unfinished task for iteration-limit testing
        elif self.scenario == "unfinished":

            return {
                "type": "action",
                "thought": "I am still gathering information.",
                "tool": "get_weather",
                "args": {"city": "Chennai"}
            }


# ==========================================
# TOKEN ESTIMATION
# ==========================================

def estimate_tokens(data):
    """
    Simple mock token estimation.
    Approximately 4 characters = 1 token.
    """
    return max(1, len(str(data)) // 4)


# ==========================================
# AGENT LOOP
# ==========================================

def run_agent(task, llm, token_budget=TOKEN_BUDGET):

    messages = [
        {"role": "user", "content": task}
    ]

    iterations = 0
    total_tokens = 0

    print("\nUSER TASK:", task)
    print("=" * 60)

    while iterations < MAX_ITERATIONS:

        # Get LLM response
        response = llm(messages)

        # Count response tokens
        response_tokens = estimate_tokens(response)
        total_tokens += response_tokens

        if total_tokens > token_budget:
            print("\nToken budget crossed!")
            print("Agent aborted safely.")
            break

        response_type = response.get("type")

        # Print thought
        print(f"\nStep {iterations + 1}")
        print("Thought:", response.get("thought", "No thought provided"))

        # Stop if final answer is returned
        if response_type == "final":

            print("\nFinal answer:", response["answer"])

            messages.append({
                "role": "assistant",
                "content": response["answer"]
            })

            break

        # Stop if LLM returns terminal signal
        if response_type == "terminal":

            print("\nTerminal signal received:")
            print(response.get("message", "Agent stopped"))

            break

        # Validate action type
        if response_type != "action":
            print("\nError: Invalid LLM response type")
            break

        tool_name = response.get("tool")
        args = response.get("args", {})

        # Display action
        formatted_args = ", ".join(
            f"{key}={value!r}" for key, value in args.items()
        )

        print(
            f"Action: {tool_name}({formatted_args})"
        )

        # Execute tool
        observation = execute_tool(tool_name, args)

        # Count observation tokens
        observation_tokens = estimate_tokens(observation)
        total_tokens += observation_tokens

        print("Observation:", observation)

        # Stop if token budget is crossed
        if total_tokens > token_budget:
            print("\nToken budget crossed!")
            print("Agent aborted safely.")
            break

        # Save observation for next LLM call
        messages.append({
            "role": "assistant",
            "content": str(response)
        })

        messages.append({
            "role": "tool",
            "content": str(observation)
        })

        iterations += 1

        # Stop if tool returns terminal signal
        if (
            isinstance(observation, dict)
            and observation.get("terminal") is True
        ):
            print("\nTool returned terminal signal.")
            break

    else:
        print("\nMAX_ITERATIONS reached!")
        print("Agent stopped safely to prevent an infinite loop.")

    print("\n" + "=" * 60)
    print("Total iterations:", iterations)
    print("Total tokens used:", total_tokens)
    print("Agent run completed.")


# ==========================================
# TEST CASES
# ==========================================

if __name__ == "__main__":

    # TEST 1: Successful task
    print("\nTEST 1: SUCCESSFUL AGENT TASK")

    task1 = (
        "Find the size of company Zoho (mock) "
        "and calculate 15% of its employee count"
    )

    llm1 = MockLLM(scenario="success")

    run_agent(task1, llm1)

    # TEST 2: Unfinished task
    print("\n\nTEST 2: ITERATION LIMIT TEST")

    task2 = "Keep searching until all required information is found"

    llm2 = MockLLM(scenario="unfinished")

    run_agent(task2, llm2)

    print("\nTASK 2 TESTING COMPLETED")


