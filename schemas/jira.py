from pydantic import BaseModel, Field

class Story(BaseModel):
    title: str
    description: str
    acceptance_criteria: list[str] = Field(default_factory=list)
    story_points: int | None = None
    story_points_rationale: str | None = None

class StoryList(BaseModel):
    stories: list[Story] = Field(default_factory=list)

class Epic(BaseModel):
    title: str
    description: str
    stories: list[Story] = Field(default_factory=list)

class EpicList(BaseModel):
    epics: list[Epic] = Field(default_factory=list)