from dotenv import load_dotenv
import os

load_dotenv()

JIRA_URL = os.getenv("JIRA_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL")

for name, val in [("JIRA_URL", JIRA_URL), 
                  ("JIRA_EMAIL", JIRA_EMAIL), 
                  ("JIRA_API_TOKEN", JIRA_API_TOKEN), 
                  ("OPENAI_API_KEY", OPENAI_API_KEY), 
                  ("LLM_MODEL", LLM_MODEL)]:
    if not val:
        raise EnvironmentError(f"Missing required env variable: {name}")