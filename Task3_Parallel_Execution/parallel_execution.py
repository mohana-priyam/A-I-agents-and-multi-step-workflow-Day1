
import asyncio
import random
import time


# ==========================================
# TASK 3: PARALLEL EXECUTION
# ==========================================

MAX_RETRIES = 2


# ==========================================
# THREE ASYNC MOCK TOOLS
# ==========================================

async def tool_1():
    await asyncio.sleep(1)
    return "Tool 1 completed successfully"


async def tool_2():
    await asyncio.sleep(1)

    # Random failure
    if random.random() < 0.5:
        raise TimeoutError("timeout")

    return "Tool 2 completed successfully"


async def tool_3():
    await asyncio.sleep(1)
    return "Tool 3 completed successfully"


# ==========================================
# SEQUENTIAL EXECUTION
# ==========================================

async def run_sequential():

    start = time.perf_counter()

    await tool_1()

    # Use stable mock execution for timing comparison
    await asyncio.sleep(1)

    await tool_3()

    elapsed = time.perf_counter() - start

    print(f"Sequential: {elapsed:.1f} s")


# ==========================================
# PARALLEL EXECUTION
# ==========================================

async def run_parallel():

    start = time.perf_counter()

    results = await asyncio.gather(
        tool_1(),
        tool_2(),
        tool_3(),
        return_exceptions=True
    )

    elapsed = time.perf_counter() - start

    print(f"Parallel: {elapsed:.1f} s")

    return results


# ==========================================
# AGENT ERROR RECOVERY
# ==========================================

async def recover_tool(tool_name, tool_function, observation):

    retry_count = 0

    while isinstance(observation, Exception):

        # Send error to LLM as observation
        print(
            f"\n{tool_name} failed: {observation}"
            " -> observation sent to LLM"
        )

        if retry_count >= MAX_RETRIES:
            print(f"{tool_name}: maximum retries reached")
            return observation

        retry_count += 1

        print(f"LLM decision: retry {tool_name}")
        print(f"Retry {retry_count}...")

        try:
            observation = await tool_function()

            print(
                f"{tool_name}: retry {retry_count} succeeded"
            )

        except Exception as error:
            observation = error
            print(f"{tool_name}: retry {retry_count} failed: {error}")

    return observation


# ==========================================
# MAIN AGENT WORKFLOW
# ==========================================

async def main():

    print("TASK 3: PARALLEL EXECUTION AND ERROR RECOVERY")
    print("=" * 55)

    # Sequential timing
    print("\n1. SEQUENTIAL EXECUTION")

    await run_sequential()

    # Make random behavior reproducible for testing
    random.seed(1)

    # Parallel execution
    print("\n2. PARALLEL EXECUTION")

    results = await run_parallel()

    print("\n3. TOOL OBSERVATIONS AND ERROR RECOVERY")

    tool_names = ["Tool 1", "Tool 2", "Tool 3"]

    tool_functions = [tool_1, tool_2, tool_3]

    final_results = []

    for name, function, result in zip(
        tool_names,
        tool_functions,
        results
    ):

        if isinstance(result, Exception):

            result = await recover_tool(
                name,
                function,
                result
            )

        else:
            print(f"{name}: {result}")

        final_results.append(result)

    print("\n4. FINAL RESULTS")

    for name, result in zip(tool_names, final_results):
        print(f"{name}: {result}")

    print("\nTASK 3 COMPLETED")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    asyncio.run(main())





