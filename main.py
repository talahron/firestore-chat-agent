from simple_chat_agent import SimpleChatAgent

agent = SimpleChatAgent(
    project_id="ministry-of-justice-440809",
    region="us-central1",                   # או me-west1/europe-west1 לפי זמינות המודל
    model_name="gemini-2.0-flash-001",      # ודא מודל זמין באזור
    cred_path=r"C:\Users\Sivan\Projects\firestore\service-account.json",
    collection="llm_sessions123"
)

print(agent.run("what's 2+2?"))
print(agent.run("Tell me a short story about a brave data scientist."))
doc_id = agent.save_history()
print("Saved doc:", doc_id)