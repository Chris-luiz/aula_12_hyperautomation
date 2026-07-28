from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

import os
import pickle

SCOPES = [
    "https://www.googleapis.com/auth/drive"
]

PASTA_DOCUMENTOS_OK = "1bsTPbIwscXfwFdlk7Nf4_5CvtaOqsoXU"
PASTA_DOCUMENTOS_PENDENTES = "1Hz8VRIPzTWHS5CjXwb9BrE7Ev5wALW9P"


def autenticar_google_drive():

    creds = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secret.json",
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build(
        "drive",
        "v3",
        credentials=creds
    )


def upload_arquivo(
    service,
    caminho_arquivo,
    pasta_id
):

    metadata = {
        "name": os.path.basename(caminho_arquivo),
        "parents": [pasta_id]
    }

    media = MediaFileUpload(
        caminho_arquivo,
        resumable=True
    )

    arquivo = service.files().create(
        body=metadata,
        media_body=media,
        fields="id,name"
    ).execute()

    print(
        f"Upload realizado: {arquivo['name']}"
    )