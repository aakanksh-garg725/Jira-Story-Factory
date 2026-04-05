from langchain_openai import ChatOpenAI
from schemas.jira import Epic, EpicList
from config.settings import OPENAI_API_KEY, LLM_MODEL

llm = ChatOpenAI(model=LLM_MODEL, api_key=OPENAI_API_KEY)
structured_llm = llm.with_structured_output(EpicList)

def generate_epics(feature_description: str) -> list[Epic]:
    prompt = f"""
        You are an Senior Agile Aroduct Manager with 10 years of experience 
        breaking down features into well structred epics.

        Given the following feature idea, generate between 2 and 4 high level epics.

        Rules:
        - Generate a minimum of 2 epics and a maximum of 4 epics
        - Each epic should represent a distinct major area of work
        - Keep epic titles short and clear
        - Do not generate stories, only epics

        Feature: {feature_description}
    """
    result = structured_llm.invoke(prompt)

    return result.epics

if __name__ == "__main__":
    epics = generate_epics("Create a sign-up/sign-in system using email and password authentication")
    for epic in epics:
        print(f"\nEpic: {epic.title}")
        print(f"    {epic.description}")