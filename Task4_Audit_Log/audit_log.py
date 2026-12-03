
import json
import re
import uuid
from pathlib import Path
from datetime import datetime, timezone

# ==========================================
# TASK 4: AUDIT LOG
# ==========================================

LOG_FILE = Path(__file__).parent / "audit_logs.jsonl"


# ==========================================
# SENSITIVE DATA MASKING
# ==========================================

def mask_sensitive(data):

    if isinstance(data, dict):
        masked = {}

        for key, value in data.items():

            if re.search(
                r"api[_-]?key|password|secret|access[_-]?token",
                str(key),
                re.IGNORECASE
            ):
                masked[key] = "****"

            else:
                masked[key] = mask_sensitive(value)

        return masked

    if isinstance(data, list):
        return [mask_sensitive(item) for item in data]

    if isinstance(data, str):

        # Mask email addresses
        data = re.sub(
            r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
            "****@****.***",
            data
        )

        # Mask API keys such as sk-xxxxxxxx
        data = re.sub(
            r"\bsk-[A-Za-z0-9_-]{8,}\b",
            "****",
            data
        )

        # Mask values such as API_KEY=123456
        data = re.sub(
            r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*[^,\s]+",
            r"\1=****",
            data
        )

        return data

    return data


# ==========================================
# TOKEN ESTIMATION
# ==========================================

def estimate_tokens(data):

    return max(1, len(str(data)) // 4)


# ==========================================
# LOG STEP
# ==========================================

def log_step(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens
):

    record = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "thought": mask_sensitive(thought),
        "action": mask_sensitive(action),
        "action_input": mask_sensitive(action_input),
        "observation": mask_sensitive(observation),
        "tokens": tokens
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:

        file.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )

    return record


# ==========================================
# GET FULL RUN AUDIT TRAIL
# ==========================================

def get_run(run_id):

    records = []

    if not LOG_FILE.exists():
        print("No audit log file found.")
        return records

    with open(LOG_FILE, "r", encoding="utf-8") as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            if record["run_id"] == run_id:
                records.append(record)

    records.sort(key=lambda item: item["step"])

    print("\nAUDIT TRAIL")
    print("=" * 60)

    if not records:
        print("No records found for this run.")
        return records

    for record in records:

        print("\nRun ID:", record["run_id"])
        print("Timestamp:", record["timestamp"])
        print("Step:", record["step"])
        print("Thought:", record["thought"])
        print("Action:", record["action"])
        print("Action Input:", record["action_input"])
        print("Observation:", record["observation"])
        print("Tokens:", record["tokens"])

        print("-" * 60)

    return records


# ==========================================
# MOCK AGENT TASKS
# ==========================================

def run_agent_task(task_name, steps):

    run_id = str(uuid.uuid4())

    print("\nRunning:", task_name)
    print("Run ID:", run_id)

    for step_number, step_data in enumerate(steps, start=1):

        thought = step_data["thought"]
        action = step_data["action"]
        action_input = step_data["action_input"]
        observation = step_data["observation"]

        tokens = estimate_tokens({
            "thought": thought,
            "action": action,
            "action_input": action_input,
            "observation": observation
        })

        log_step(
            run_id=run_id,
            step=step_number,
            thought=thought,
            action=action,
            action_input=action_input,
            observation=observation,
            tokens=tokens
        )

        print(f"Step {step_number}: {action} -> {observation}")

    return run_id


# ==========================================
# FASTAPI BONUS ENDPOINT
# ==========================================

try:

    from fastapi import FastAPI, HTTPException

    app = FastAPI(title="Agent Audit Log API")

    @app.get("/runs/{run_id}")
    def get_run_endpoint(run_id: str):

        records = []

        if LOG_FILE.exists():

            with open(LOG_FILE, "r", encoding="utf-8") as file:

                for line in file:

                    if line.strip():

                        record = json.loads(line)

                        if record["run_id"] == run_id:
                            records.append(record)

        records.sort(key=lambda item: item["step"])

        if not records:
            raise HTTPException(
                status_code=404,
                detail="Run ID not found"
            )

        return {
            "run_id": run_id,
            "total_steps": len(records),
            "audit_trail": records
        }

except ImportError:

    app = None
    print("FastAPI not installed. Bonus API unavailable.")


# ==========================================
# MAIN TESTING
# ==========================================

if __name__ == "__main__":

    print("TASK 4: AUDIT LOG")
    print("=" * 60)

    # Remove old test log to get clean output
    if LOG_FILE.exists():
        LOG_FILE.unlink()

    # RUN 1
    run1 = run_agent_task(
        "Company Search",
        [
            {
                "thought": "Search for Zoho company details.",
                "action": "search_company",
                "action_input": {
                    "name": "Zoho",
                    "api_key": "sk-123456789ABC"
                },
                "observation": "Zoho has 18000 employees."
            },
            {
                "thought": "Send company report to user.",
                "action": "send_email",
                "action_input": {
                    "to": "user@example.com",
                    "body": "Zoho employee report"
                },
                "observation": "Email request processed."
            }
        ]
    )

    # RUN 2
    run2 = run_agent_task(
        "Weather Search",
        [
            {
                "thought": "Check Chennai weather.",
                "action": "get_weather",
                "action_input": {"city": "Chennai"},
                "observation": "Sunny, 32°C"
            },
            {
                "thought": "Prepare weather summary.",
                "action": "summarize_weather",
                "action_input": {"city": "Chennai"},
                "observation": "Weather summary completed."
            }
        ]
    )

    # RUN 3
    run3 = run_agent_task(
        "Calculation",
        [
            {
                "thought": "Calculate 15 percent.",
                "action": "calculate",
                "action_input": {"expression": "18000*0.15"},
                "observation": "2700"
            },
            {
                "thought": "Prepare final result.",
                "action": "final_answer",
                "action_input": {"result": 2700},
                "observation": "Calculation completed successfully."
            }
        ]
    )

    # VERIFY ALL RUNS
    print("\nAUDIT VERIFICATION")
    print("=" * 60)

    for run_id in [run1, run2, run3]:

        records = get_run(run_id)

        print(
            f"Verified run {run_id}: "
            f"{len(records)} steps stored"
        )

    # SUBMISSION: PRINT ONE FULL AUDIT TRAIL
    print("\nSUBMISSION: COMPLETE AUDIT TRAIL FOR RUN 1")

    get_run(run1)

    print("\nJSONL FILE:", LOG_FILE)
    print("Total agent runs: 3")
    print("Total audit records: 6")
    print("\nTASK 4 COMPLETED")

