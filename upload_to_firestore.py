# pip install google-cloud-firestore
# Comments explain what each line does.

import json
from google.cloud import firestore
from google.oauth2 import service_account

PROJECT_ID = "ministry-of-justice-440809"   # Project ID
CRED_PATH  = r"C:\Users\Sivan\Projects\firestore\service-account.json"  # SA key path
COLLECTION = "protocols"                    # Target collection
JSON_PATH  = r"C:\Users\Sivan\Projects\firestore\data.json"             # JSON file path

# Builds Firestore client from the service account file.
creds = service_account.Credentials.from_service_account_file(CRED_PATH)
db = firestore.Client(project=PROJECT_ID, credentials=creds)

# Loads JSON payload from file.
with open(JSON_PATH, "r", encoding="utf-8") as f:
    payload = json.load(f)

# Writes one document or multiple documents with auto-ID.
col = db.collection(COLLECTION)
if isinstance(payload, dict):
    col.add(payload)                       # Inserts single document
    print("Inserted 1 document")
elif isinstance(payload, list):
    for doc in payload:                    # Inserts each document
        col.add(doc)
    print(f"Inserted {len(payload)} documents")
else:
    raise ValueError("JSON must be an object or a list of objects.")
