from google.oauth2 import service_account
from googleapiclient.discovery import build

# Use service account or OAuth credentials
SCOPES = ["https://www.googleapis.com/auth/documents.readonly"]
DOCUMENT_ID = "1sxMgykjE9nn-qKll87iVc6sr8JR8b9pldJoG-RVXeiI"

creds = service_account.Credentials.from_service_account_file(
    "credentials.json", scopes=SCOPES
)

service = build("docs", "v1", credentials=creds)

# Retrieve the document
document = service.documents().get(documentId=DOCUMENT_ID).execute()

print("Document Title: {}".format(document.get("title")))
for content in document.get("body").get("content"):
    if "paragraph" in content:
        for element in content["paragraph"]["elements"]:
            text_run = element.get("textRun")
            if text_run:
                print(text_run.get("content"))
