from langchain_openai import ChatOpenAI
from schemas.jira import Epic, Story, StoryList
from config.settings import OPENAI_API_KEY, LLM_MODEL

llm = ChatOpenAI(model=LLM_MODEL, api_key=OPENAI_API_KEY)
structured_llm = llm.with_structured_output(StoryList)

def generate_stories(epic: Epic) -> list[Story]:
    prompt = f"""
        You are a Senior Agile Product Manager with 10 years of experience 
        writing clear and actionable user stories.

        Given the following epic, generate between 3 and 5 user stories.

        Rules:
        - Generate a minimum of 3 stories and a maximum of 5 stories
        - Each story description must follow: "As a [user], I want [goal] so that [benefit]"
        - Each story must between 2 and 4 acceptance criteria
        - Keep stories small and focused
        - Each story should be directly related to the epic
        - Do not overlap stories with each other

        Epic Title: {epic.title}
        Epic Description: {epic.description}
    """

    result = structured_llm.invoke(prompt)

    return result.stories

if __name__ == "__main__":
    test_epic = Epic(
        title="Google OAuth Integration", 
        description="Allow user to log in using their Google account"
    )

    stories = generate_stories(test_epic)
    for story in stories:
        print(f"\nSTORY: {story.title}")
        print(f"    {story.description}")
        for ac in story.acceptance_criteria:
            print(f"    - {ac}")