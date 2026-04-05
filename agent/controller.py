from schemas.agent import AgentState
from tools.validate_feature import validate_feature
from tools.generate_epics import generate_epics
from tools.generate_stories import generate_stories
from tools.estimate_story_points import estimate_story_points
from agent.logger import log_step, log_clarification, log_error, log_complete

MAX_RETRIES = 3

STEP_1 = "Step 1: Fetching feature description from User"
STEP_2 = "Step 2: Validating feature description"
STEP_3 = "Step 3: Generating epics"
STEP_4 = "Step 4: Generating user stories"
STEP_5 = "Step 5: Estimating story points"
STEP_6 = "Step 6: Displaying feature breakdown"

def run_with_retry(func, *args, step: str, recovery_message: str, state: AgentState):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return func(*args)
        except Exception as e:
            error = str(e)
            state.add_error(error)
            if attempt < MAX_RETRIES:
                log_error(
                    step=step,
                    error=error,
                    recovery=f"Attempt {attempt} of {MAX_RETRIES} failed, retrying"
                )
            else:
                log_error(
                    step=step,
                    error=error,
                    recovery=recovery_message
                )
                raise

def collect_user_input(state: AgentState):
    state.set_step(STEP_1)

    print("\nWelcome to the Jira Story Factory!")
    print("I will help you break down your feature into epics and stories.")

    while not state.feature_description:
        feature = input("\nDescribe the feature you want to build: ").strip()
        if feature:
            state.feature_description = feature
            state.add_message("User", feature)
        else:
            print("Feature descripttion cannot be empty, please try again.")

    log_step(
        step=STEP_1,
        tool="User input",
        input="Describe the feature you want to build",
        purpose="Fetch the feature description from the User",
        result=f"Feature description recieved: {feature}",
        next_step="Validate feature description"
    )

def validate_feature_step(state: AgentState):
    state.set_step(STEP_2)

    result = run_with_retry(
        validate_feature,
        state.feature_description,
        step=str(STEP_2),
        recovery_message="Could not validate input after 3 attempts",
        state=state
    )

    if result.needs_clarification:
        state.needs_clarification = True
        state.clarification_question = result.question

        log_step(
            step=STEP_2,
            tool="validate_feature",
            input=state.feature_description,
            purpose="Check if feature description is specific enough",
            result=f"Input is too vague.",
            next_step="Ask user for clarification"
        )

        log_clarification(result.reason)

        response = input(f" Question: {result.question}\nYour answer: ").strip()
        state.clarification_response = response
        state.add_message("AI", result.question)
        state.add_message("User", response)

    else:
        log_step(
            step=STEP_2,
            tool="validate_feature",
            input=state.feature_description,
            purpose="Check if feature description is specific enough",
            result="Input is specific enough to proceed",
            next_step="Generate epics"
        )

def generate_all_epics(state: AgentState):
    state.set_step(STEP_3)

    feature_description = state.build_final_description()

    epics = run_with_retry(
        generate_epics,
        feature_description,
        step=STEP_3,
        recovery_message="Could not generate epics after 3 attempts",
        state=state
    )

    state.epics = epics

    log_step(
        step=STEP_3,
        tool="generate_epics",
        input=feature_description,
        purpose="Break the feature description into epics",
        result=f"Generated {len(epics)} epics",
        next_step="Generate stories for each epic"
    )

def generate_all_stories(state: AgentState):
    state.set_step(STEP_4)

    total_stories = 0

    for epic in state.epics:
        stories = run_with_retry(
            generate_stories,
            epic,
            step=STEP_4,
            recovery_message=f"Could not generate stories for epic '{epic.title}' after 3 attempts",
            state=state
        )

        epic.stories = stories
        total_stories += len(stories)

    log_step(
        step=STEP_4,
        tool="generate_stories",
        input=f"{len(state.epics)} Epics",
        purpose="Break each epic into actionable user stories",
        result=f"Generated {total_stories} stories across {len(state.epics)} epics",
        next_step="Estimate story points"
    )

def estimate_all_points(state: AgentState):
    state.set_step(STEP_5)

    for epic in state.epics:
        for story in epic.stories:
            estimate = run_with_retry(
                estimate_story_points,
                story,
                step=STEP_5,
                recovery_message=f"Could not estimate points for '{story.title}' after 3 attempts",
                state=state
            )

    log_step(
        step=STEP_5,
        tool="estimate_story_points",
        input=f"{sum(len(epic.stories) for epic in state.epics)} stories",
        purpose="Estimate story points using Fibonacci scale",
        result=f"Generated story points for {sum(len(epic.stories) for epic in state.epics)} stories",
        next_step="Display feature breakdown"
    )


def display_summary(state: AgentState):
    state.set_step(STEP_6)

    total_stories = sum(len(epic.stories) for epic in state.epics)

    log_complete(
        project_key=state.jira_project_key,
        epic_count=len(state.epics),
        story_count=total_stories
    )

    print("\n" + "=" * 100)
    print("FULL BREAKDOWN")
    print("=" * 100)
    print(f"  Feature: {state.feature_description}")
    print(f"  Project: {state.jira_project_key}")
    print("=" * 100)

    for i, epic in enumerate(state.epics, 1):
        print("-" * 80)
        print(f"EPIC {i}: {epic.title}")
        print(f"Description: {epic.description}")
        for j, story in enumerate(epic.stories, 1):
            print("-" * 60)
            print(f"STORY {j}: {story.title}")
            print(f"Description: {story.description}")
            print(f"\nAcceptance Criteria:")
            for ac in story.acceptance_criteria:
                print(f"    - {ac}")
            print(f"\nPoints: {story.story_points} — {story.story_points_rationale}")
            
    print("\n" + "=" * 60)


def run(state: AgentState | None = None):
    if state is None:
        state = AgentState()

    try:
        collect_user_input(state)
        validate_feature_step(state)
        generate_all_epics(state)
        generate_all_stories(state)
        estimate_all_points(state)
        display_summary(state)
        state.is_complete = True

    except Exception as e:
        state.add_error(str(e))
        log_error(
            step=state.current_step or "Unknown",
            error=str(e),
            recovery="Agent encountered an unrecoverable error and must exit"
        )

    return state


if __name__ == "__main__":
    run()