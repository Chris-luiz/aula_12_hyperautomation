import imaplib
import email as email_module
from email.header import decode_header
import os
import socket
from email.utils import parseaddr

from envio_email import (
    enviar_confirmacao,
    enviar_pendencia
)

from dotenv import load_dotenv
from pathlib import Path

from drive import (
    autenticar_google_drive,
    upload_arquivo,
    PASTA_DOCUMENTOS_OK,
    PASTA_DOCUMENTOS_PENDENTES
)

load_dotenv(
    Path(__file__).parent.parent / ".env"
)

EMAIL = os.getenv("EMAIL")
SENHA_APP = os.getenv("SENHA_APP")

print("EMAIL carregado:", EMAIL)
print(
    "SENHA_APP carregada:",
    SENHA_APP is not None
)

PASTA_DOWNLOAD = "downloads"


def conectar_email():

    print("\nTestando DNS...")

    ip = socket.gethostbyname(
        "imap.gmail.com"
    )

    print(
        f"imap.gmail.com -> {ip}"
    )

    print("Conectando ao Gmail...")

    mail = imaplib.IMAP4_SSL(
        "imap.gmail.com",
        993
    )

    print("Realizando login...")

    mail.login(
        EMAIL,
        SENHA_APP
    )

    print(
        "Login realizado com sucesso!"
    )

    return mail


def decodificar_texto(texto):

    if texto is None:
        return ""

    valor, encoding = decode_header(
        texto
    )[0]

    if isinstance(valor, bytes):

        return valor.decode(
            encoding or "utf-8",
            errors="ignore"
        )

    return valor


def documentacao_completa(
    lista_arquivos
):

    encontrou_rg = False
    encontrou_cpf = False
    encontrou_comprovante = False

    for arquivo in lista_arquivos:

        nome = arquivo.lower()

        if "rg" in nome:
            encontrou_rg = True

        if "cpf" in nome:
            encontrou_cpf = True

        if "comprovante" in nome:
            encontrou_comprovante = True

    return (
        encontrou_rg
        and encontrou_cpf
        and encontrou_comprovante
    )


def baixar_anexos_pdf(mail):

    LIMITE_EMAILS = 10

    os.makedirs(
        PASTA_DOWNLOAD,
        exist_ok=True
    )

    mail.select("INBOX")

    status, mensagens = mail.search(
        None,
        "UNSEEN"
    )

    if status != "OK":
        print(
            "Erro ao buscar mensagens."
        )
        return

    ids_emails = mensagens[0].split()

    ids_emails = ids_emails[-LIMITE_EMAILS:]
    ids_emails.reverse()

    if not ids_emails:

        print(
            "Nenhum e-mail não lido encontrado."
        )
        return

    print(
        f"\n{len(ids_emails)} e-mail(s) encontrados.\n"
    )

    service = autenticar_google_drive()

    for email_id in ids_emails:

        status, dados = mail.fetch(
            email_id,
            "(RFC822)"
        )

        if status != "OK":
            continue

        mensagem = email_module.message_from_bytes(
            dados[0][1]
        )

        assunto = decodificar_texto(
            mensagem.get("Subject")
        )

        remetente = mensagem.get("From")

        if (
            "Atendimento - Documentação Completa"
            not in assunto
        ):
            print(
                f"Ignorando e-mail: {assunto}"
            )
            continue

        print("\n" + "=" * 50)
        print(f"Assunto: {assunto}")
        print(f"Remetente: {remetente}")

        encontrou_pdf = False
        arquivos_baixados = []

        for parte in mensagem.walk():

            content_disposition = str(
                parte.get(
                    "Content-Disposition"
                )
            )

            if (
                "attachment"
                not in content_disposition
            ):
                continue

            nome_arquivo = (
                parte.get_filename()
            )

            if not nome_arquivo:
                continue

            nome_arquivo = (
                decodificar_texto(
                    nome_arquivo
                )
            )

            if not nome_arquivo.lower().endswith(
                ".pdf"
            ):
                continue

            caminho = os.path.join(
                PASTA_DOWNLOAD,
                nome_arquivo
            )

            with open(
                caminho,
                "wb"
            ) as arquivo:

                arquivo.write(
                    parte.get_payload(
                        decode=True
                    )
                )

            encontrou_pdf = True

            arquivos_baixados.append(
                nome_arquivo
            )

            print(
                f"PDF salvo: {caminho}"
            )

        if encontrou_pdf:

            print(
                "\nDocumentos encontrados:"
            )

            for arquivo in arquivos_baixados:
                print(
                    f" - {arquivo}"
                )

            if documentacao_completa(
                arquivos_baixados
            ):

                print(
                    "\nDocumentação COMPLETA."
                )
                nome, email_cliente = parseaddr(
                    remetente
                )
                print(
                    f"Enviando confirmação para: {email_cliente}"
                )

                enviar_confirmacao(
                    email_cliente
                )

                pasta_destino = (
                    PASTA_DOCUMENTOS_OK
                )

            else:

                print(
                    "\nDocumentação INCOMPLETA."
                )
                nome, email_cliente = parseaddr(
                    remetente
                )
                documentos_faltantes = []
                nomes = [
                    a.lower()
                    for a in arquivos_baixados
                ]
                if not any("rg" in a for a in nomes):
                    documentos_faltantes.append("RG")

                if not any("cpf" in a for a in nomes):
                    documentos_faltantes.append("CPF")
                
                if not any(
                    "comprovante" in a
                    for a in nomes
                ):
                    documentos_faltantes.append(
                    "Comprovante de Residência"
                )
                print(
                    f"Enviando pendência para: {email_cliente}"
                )
                enviar_pendencia(
                    email_cliente,
                    documentos_faltantes
                )

                pasta_destino = (
                    PASTA_DOCUMENTOS_PENDENTES
                )

            for arquivo in arquivos_baixados:

                caminho = os.path.join(
                    PASTA_DOWNLOAD,
                    arquivo
                )

                upload_arquivo(
                    service,
                    caminho,
                    pasta_destino
                )

            mail.store(
                email_id,
                "+FLAGS",
                "\\Seen"
            )

        else:

            print(
                "Nenhum PDF encontrado."
            )

        print("=" * 50)


def main():

    try:

        mail = conectar_email()

        baixar_anexos_pdf(
            mail
        )

        mail.logout()

        print(
            "\nProcesso finalizado."
        )

    except Exception as erro:

        print(
            f"\nErro: {erro}"
        )


if __name__ == "__main__":
    main()