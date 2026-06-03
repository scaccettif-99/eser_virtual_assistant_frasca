import os
import chainlit as cl
from dotenv import load_dotenv
from chat_logic import ChatLogic

# Caricamento delle variabili d'ambiente dal file .env
load_dotenv()

OPENAI_KEY = os.getenv("OPENAI_KEY")
RESEND_KEY = os.getenv("RESEND_KEY")
ASSISTANT_ID = os.getenv("ASSISTANT_ID")


@cl.on_chat_start
def on_chat_start():
    """
    Inizializza la sessione di chat.
    Crea una nuova istanza di ChatLogic con le credenziali API.
    """
    cl.user_session.set(
        "chat_logic",
        ChatLogic(
            openai_key=OPENAI_KEY,
            resend_key=RESEND_KEY,
            assistant_id=ASSISTANT_ID,
        ),
    )


@cl.on_message
async def main(message: cl.Message):
    """
    Gestisce ogni messaggio ricevuto dall'utente.

    Flusso:
    1. Estrae il testo del messaggio
    2. Lo processa tramite ChatLogic (che chiama l'assistente OpenAI)
    3. Invia la risposta di Aurora all'utente
    """
    user_message = message.content

    chat_logic = cl.user_session.get("chat_logic")
    response = chat_logic.process_message(user_message)

    await cl.Message(
        author="Aurora",
        content=response,
    ).send()
