from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from config.settings import OPENAI_API_KEY, LLM_MODEL

class ValidationResult(BaseModel):
    needs_clarification: bool = Field(description="True if the feature description is to vague")
    question: str | None = Field(
        default=None,
        description="The clarigying question to ask the User if needs_clarification is True"
    )
    reason: str | None = Field(
        default=None,
        description="Description of why clarification is needed"
    )
    
llm = ChatOpenAI(model=LLM_MODEL, api_key=OPENAI_API_KEY)
structured_llm = llm.with_structured_output(ValidationResult)

def validate_feature(feature_description: str) -> ValidationResult:
    prompt = f"""
        You are a Senior Agile Product Manager with 10 years of experience evaluating feature requests.

        Evaluate whether the following feature description is specific enough 
        to generate meaningful epics and user stories.

        A description is TOO VAGUE if it:
        - Lacks any specific functionality or scope
        - Could mean many completely different things
        - Has no indication of who the users are or what they need
        - Is a single generic word or phrase

        A description is SPECIFIC ENOUGH if it:
        - Describes a clear feature or functionality
        - Gives enough context to understand the scope
        - Even if brief, points to a clear area of work

        If clarification is needed, ask ONE specific question that would give you 
        the most useful information to proceed.

        Feature description: {feature_description}
    """

    result = structured_llm.invoke(prompt)

    return result

if __name__ == "__main__":
    test_features = [
        "improve the app",
        "add authentication",
        "add a login system with Google OAuth support"
    ]

    for feature in test_features:
        print(f"\nInput: '{feature}'")
        result = validate_feature(feature)
        print(f"Needs clarification: {result.needs_clarification}")
        if result.needs_clarification:
            print(f"Question: {result.question}")
            print(f"Reason: {result.reason}")
        print("-" * 60)