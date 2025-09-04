# Comments only say what each line/function does.

import os
from uuid import uuid4
from datetime import datetime, timezone
from typing import List
from google.oauth2 import service_account
from google.cloud import firestore
from pydantic_ai import Agent, Tool
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.models.google import GoogleModel
import pydantic_core  # for to_jsonable_python conversion

class SimpleChatAgent:
    # Builds an agent with a storytelling tool and prepares Firestore/Vertex config.
    def __init__(self, project_id: str, region: str, model_name: str, cred_path: str, collection: str = "llm_sessions"):
        self.project_id, self.region, self.collection = project_id, region, collection
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred_path                       # ADC for Vertex
        self.creds = service_account.Credentials.from_service_account_file(cred_path)  # Firestore creds
        provider = GoogleProvider(location=region)                # Vertex provider
        model = GoogleModel(model_name, provider=provider)                             # Gemini model

        # Defines a storytelling tool (~30 words) using a nested agent with the same model.
        @Tool
        def tell_story(topic: str) -> str:
            """Generate a ~30-word micro-story about `topic`. Max 35 words."""
            story_agent = Agent(model, system_prompt="Short storyteller. ~30 words. Hard cap 35.")
            return story_agent.run_sync(topic).data

        # Main agent with tool + strict rule to use it and output a 5-word summary.
        sys_prompt = (
            "You have a tool `tell_story(topic:str)` that writes a ~30-word story.\n"
            "- If the user asks for a story (or similar: tale, short story, bedtime story): CALL THE TOOL.\n"
            "- After the tool returns, OUTPUT ONLY a five-word summary of that story. Exactly 5 words."
        )
        self.agent = Agent(model, system_prompt=sys_prompt, tools=[tell_story])        # Agent with tool
        self.history: List = []                                                        # Built-in message list

    # Runs one turn and appends new messages to built-in history.
    def run(self, user_text: str) -> str:
        result = self.agent.run_sync(user_text, message_history=self.history)          # One turn with tools
        self.history.extend(result.new_messages())                                      # Appends tool/tool-result/msg
        return result.data                                                             # Returns assistant text

    # Saves history to Firestore using doc_id = "<timestamp>_<session_id>".
    def save_history(self, session_id: str | None = None, timestamp: str | None = None) -> str:
        session_id = session_id or uuid4().hex                                         # Generates session id
        timestamp = timestamp or datetime.now(timezone.utc).isoformat()                 # ISO-8601 UTC
        doc_id = f"{timestamp.replace(':','-')}_{session_id}"                           # Safe doc id
        jsonable = pydantic_core.to_jsonable_python(self.history)                       # Converts messages to JSON
        db = firestore.Client(project=self.project_id, credentials=self.creds)          # Firestore client
        db.collection(self.collection).document(doc_id).set({
            "project_id": self.project_id, "region": self.region,
            "session_id": session_id, "timestamp": timestamp, "history": jsonable
        })
        return doc_id
