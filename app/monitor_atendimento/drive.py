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
PASTA_ENCAMINHADOS = "1_MDTTzM00RNQz7MhT0GrZjmh8ILQR_N8"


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

# def criar_pasta_cliente(
#     service,
#     nome_cliente,
#     pasta_principal="Encaminhados"
# ):

#     nome_pasta = nome_cliente.strip()

#     query = (
#         f"name='{pasta_principal}' "
#         "and mimeType='application/vnd.google-apps.folder'"
#     )

#     resultado = service.files().list(
#         q=query,
#         spaces="drive",
#         fields="files(id,name)"
#     ).execute()

#     pastas = resultado.get("files", [])

#     if not pastas:
#         raise Exception(
#             f"Pasta {pasta_principal} não encontrada"
#         )

#     pasta_pai_id = pastas[0]["id"]

#     query_cliente = (
#         f"name='{nome_pasta}' "
#         f"and '{pasta_pai_id}' in parents "
#         "and mimeType='application/vnd.google-apps.folder'"
#     )

#     resultado = service.files().list(
#         q=query_cliente,
#         spaces="drive",
#         fields="files(id,name)"
#     ).execute()

#     clientes = resultado.get(
#         "files",
#         []
#     )

#     if clientes:
#         return clientes[0]["id"]

#     metadata = {
#         "name": nome_pasta,
#         "mimeType": "application/vnd.google-apps.folder",
#         "parents": [
#             pasta_pai_id
#         ]
#     }

#     pasta = service.files().create(
#         body=metadata,
#         fields="id"
#     ).execute()

#     print(
#         f"Pasta criada: {nome_pasta}"
#     )

#     return pasta["id"]
def criar_pasta_cliente(
    service,
    nome_cliente,
    pasta_pai_id
):

    query = (
        f"name='{nome_cliente}' "
        f"and '{pasta_pai_id}' in parents "
        "and mimeType='application/vnd.google-apps.folder' "
        "and trashed=false"
    )

    resultado = service.files().list(
        q=query,
        fields="files(id,name)"
    ).execute()

    pastas = resultado.get(
        "files",
        []
    )

    if pastas:
        return pastas[0]["id"]

    metadata = {
        "name": nome_cliente,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [pasta_pai_id]
    }

    pasta = service.files().create(
        body=metadata,
        fields="id,name"
    ).execute()

    print(
        f"Pasta criada: {nome_cliente}"
    )

    return pasta["id"]

def mover_para_encaminhados(
        service,
        arquivos,
        nome_cliente,
        pasta_encaminhados
):


    pasta_cliente = criar_pasta_cliente(
        service,
        nome_cliente,
        pasta_encaminhados
    )


    for arquivo in arquivos:

        caminho = os.path.join(
            "downloads",
            arquivo
        )


        upload_arquivo(
            service,
            caminho,
            pasta_cliente
        )


        print(
            f"{arquivo} enviado para {nome_cliente}"
        )