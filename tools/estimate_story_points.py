from typing import Literal
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from schemas.jira import Story
from config.settings import OPENAI_API_KEY, LLM_MODEL

class StoryPointEstimate(BaseModel):
    points: Literal[1, 2, 3, 5, 8, 13]
    rationale: str = Field(description="Brief explanation of why this estimate was chosen")

llm = ChatOpenAI(model=LLM_MODEL, api_key=OPENAI_API_KEY)
structured_llm = llm.with_structured_output(StoryPointEstimate)

def estimate_story_points(story: Story) -> Story:
    prompt = f"""
        You are a Senior Agile Product Manager with 10 years of experience 
        estimating story points using the Fibonacci Scale.

        Estimate the story points for the following user story using ONLY these
        values: 1, 2, 3, 5, 8, 13 and provide a rationale for your estimation.

        Fibonacci scale guide:
        - 1 = small change, less than an hour of work
        - 2 = simple task, a few hours of work
        - 3 = small task, about a day of work
        - 5 = medium task, a few days of work
        - 8 = large task, about a week of work
        - 13 = very large task, more than a week of work

        Consider the following when estimating:
        - Complexity of the implementation
        - Amount of unknowns and dependencies
        - Amount of testing required

        Format the rationale like shown (each section can have multiple points):
        Your overall reasoning for point estimate

        **Complexity**
            - Point 1
        
        **Unknowns and Dependencies**
            -Point 1

        **Testing**
            -Point 1

        Story Title: {story.title}
        Story Description: {story.description}
        Story Acceptance Criteria: {story.acceptance_criteria}
    """

    result = structured_llm.invoke(prompt)
    story.story_points = result.points
    story.story_points_rationale = result.rationale

    return story

def estimate_all_stories(stories: list[Story]) -> list[Story]:
    return [estimate_story_points(story) for story in stories]

if __name__ == "__main__":
    test_story = Story(
        title="Automatic Account Creation",
        description=
            """As a new user, I want an account to be automatically created for me
            when I use Google to log in so that I can start using the app immediately
            without additional steps.""",
        acceptance_criteria=[
            "If a new Google user logs in, a new account is created in our system with their Google email.",
            "Upon successful login, the user is immediately redirected to the welcome page.",
            "Account information is populated from Google account information into our system."]
    )

    estimated = estimate_story_points(test_story)
    print(f"\nTitle:     {estimated.title}")
    print(f"Points:    {estimated.story_points}")
    print(f"Rationale: {estimated.story_points_rationale}")