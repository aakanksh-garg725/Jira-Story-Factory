SEPARATOR = "-" * 70

def log_step(step: str, tool: str, input: str, purpose: str, result: str, next_step: str):
    print(f"{SEPARATOR}")
    print(f"{step}")
    print(f"  Tool: {tool}")
    print(f"  Input: {input}")
    print(f"  Purpose: {purpose}")
    print(f"  Result: {result}")
    print(f"  Next: {next_step}")


def log_error(step: str, error: str, recovery: str):
    print(f"{SEPARATOR}")
    print(f"ERROR in {step}")
    print(f"  Error: {error}")
    print(f"  Recovery: {recovery}")

def log_clarification(reason: str):
    print(f"{SEPARATOR}")
    print(f"CLARIFICATION NEEDED")
    print(f" Reason: {reason}")

def log_complete(project_key: str, epic_count: int, story_count: int):
    print(f"{SEPARATOR}")
    print(f"COMPLETE")
    print(f" Project: {project_key}")
    print(f" Epics: {epic_count}")
    print(f" Stories: {story_count}")
    
