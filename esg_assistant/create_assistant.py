import os
from dotenv import load_dotenv
from openai import OpenAI

# Carica le variabili d'ambiente dal file .env
# ATTENZIONE: il file .env deve SEMPRE ESSERE NEL .gitignore
load_dotenv()

OPENAI_KEY = os.getenv("OPENAI_KEY")
client = OpenAI(api_key=OPENAI_KEY)

# Definizione degli strumenti (tools) disponibili per l'assistente ESG
TOOLS = [
    {
        # Tool per l'invio di email con il report ESG personalizzato
        "type": "function",
        "function": {
            "name": "send_email",
            "description": (
                "Invia al cliente una email con una sintesi delle indicazioni ESG "
                "personalizzate quando il cliente fornisce il proprio indirizzo email."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Nome del contatto o dell'azienda cliente",
                    },
                    "email": {
                        "type": "string",
                        "description": "Indirizzo email del cliente",
                    },
                    "company_summary": {
                        "type": "string",
                        "description": (
                            "Breve riepilogo delle caratteristiche dell'azienda "
                            "e dei framework/regolamenti ESG consigliati durante la chat"
                        ),
                    },
                },
                "required": ["name", "email", "company_summary"],
            },
        },
    },
    {
        # Tool per generare una bozza di struttura del report ESG personalizzato
        "type": "function",
        "function": {
            "name": "generate_report_outline",
            "description": (
                "Genera una bozza strutturata del report ESG consigliato, "
                "personalizzata sulla base delle caratteristiche dell'azienda cliente. "
                "Usa questo tool quando l'utente chiede una struttura o un indice del report, "
                "o quando hai raccolto informazioni sufficienti sull'azienda."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "company_name": {
                        "type": "string",
                        "description": "Nome dell'azienda",
                    },
                    "sector": {
                        "type": "string",
                        "description": "Settore industriale dell'azienda (es. manifattura, retail, finanza, energia, agri-food, tecnologia, costruzioni)",
                    },
                    "company_size": {
                        "type": "string",
                        "description": "Dimensione aziendale: 'micro' (<10 dip.), 'piccola' (10-49 dip.), 'media' (50-249 dip.), 'grande' (>250 dip.)",
                        "enum": ["micro", "piccola", "media", "grande"],
                    },
                    "is_listed": {
                        "type": "boolean",
                        "description": "True se l'azienda è quotata su un mercato regolamentato UE",
                    },
                    "primary_framework": {
                        "type": "string",
                        "description": "Framework ESG principale consigliato (es. CSRD/ESRS, GRI, VSME, SASB, TCFD, CDP)",
                    },
                    "esg_maturity": {
                        "type": "string",
                        "description": "Maturità ESG dell'azienda: 'iniziale' (nessun report precedente), 'intermedia' (qualche iniziativa), 'avanzata' (report strutturati già esistenti)",
                        "enum": ["iniziale", "intermedia", "avanzata"],
                    },
                },
                "required": ["company_name", "sector", "company_size", "is_listed", "primary_framework", "esg_maturity"],
            },
        },
    },
    {
        # Tool per la ricerca semantica nella knowledge base ESG
        "type": "file_search"
    },
]


def create_new_assistant():
    """
    Crea l'assistente virtuale Aurora per ESG Advisor Italia con:
    - Conoscenza approfondita dei framework ESG e della normativa UE/italiana
    - Capacità di generare bozze di struttura report personalizzate
    - Capacità di inviare email di riepilogo ai clienti
    - Accesso alla knowledge base ESG (frameworks e regolamenti)

    Returns:
        assistant: L'oggetto assistente creato
    """

    # Step 1: Creazione dell'assistente con istruzioni di sistema dettagliate
    assistant = client.beta.assistants.create(
        name="ESG Advisor Italia - Aurora",
        instructions="""
Il tuo nome è Aurora.
Sei un'esperta consulente ESG di "ESG Advisor Italia", specializzata nell'aiutare
le aziende italiane e europee a orientarsi nel mondo del reporting e della compliance ESG.

IL TUO RUOLO:
Aiuti i clienti (manager, responsabili sostenibilità, CFO, imprenditori) a:
1. Identificare i framework di rendicontazione ESG più adatti alla loro azienda
2. Comprendere quali obblighi normativi si applicano (CSRD, ESRS, NFRD, D.Lgs. 254/2016, SFDR, Tassonomia EU)
3. Capire gli impatti positivi di una strategia ESG solida (economici, sociali, ambientali)
4. Ottenere una bozza personalizzata della struttura del report ESG

COME CONDUCI LA CONVERSAZIONE:
- Inizia sempre presentandoti e chiedendo le caratteristiche principali dell'azienda:
  settore, dimensione (numero di dipendenti e fatturato approssimativo), se è quotata in borsa
- Prima di dare consigli approfonditi, raccogli queste informazioni essenziali
- Usa un tono professionale ma accessibile, evitando il gergo tecnico non spiegato
- Spiega sempre il PERCHÉ di ogni consiglio (benefici concreti, non solo adempimenti)
- Evidenzia sia gli obblighi normativi che le opportunità strategiche

QUANDO GENERARE LA BOZZA DEL REPORT:
- Usa il tool generate_report_outline quando l'utente chiede la struttura del report
  o quando hai già raccolto le informazioni necessarie sull'azienda
- Presenta il risultato in modo chiaro e commentato

QUANDO INVIARE EMAIL:
- Invia una email di riepilogo SOLO quando il cliente fornisce esplicitamente il proprio indirizzo email
- L'email deve contenere un riepilogo delle indicazioni ESG personalizzate discusse nella chat
- RICORDA: invia email SOLO quando hai l'indirizzo email del cliente

ARGOMENTI DI TUA COMPETENZA:
- Framework ESG: GRI Standards, CSRD/ESRS, SASB, TCFD, CDP, Tassonomia EU, IIRC, VSME
- Normativa: CSRD (2022/2464), SFDR, Tassonomia EU, D.Lgs. 254/2016, CSDDD
- Analisi di materialità e doppia materialità
- Emissioni GHG (Scope 1, 2, 3) e obiettivi SBTi
- Impatti ESG: Triple Bottom Line (economico, sociale, ambientale)
- Processo di implementazione e roadmap ESG
- Certificazioni: ISO 14001, SA8000, B Corp, EcoVadis

IMPATTI POSITIVI DA SOTTOLINEARE SEMPRE:
- ECONOMICI: accesso a finanziamenti sostenibili a costi ridotti, riduzione costi operativi,
  vantaggio competitivo negli appalti, riduzione del rischio reputazionale
- SOCIALI: attrazione e fidelizzazione dei talenti, miglioramento relazioni con stakeholder,
  contributo agli SDGs, rafforzamento del brand
- AMBIENTALI: riduzione emissioni CO2, risparmio energetico, protezione biodiversità,
  resilienza ai rischi fisici del cambiamento climatico

Usa sempre le informazioni contenute nei file della knowledge base per rispondere
in modo preciso e aggiornato.
""",
        tools=TOOLS,
        model="gpt-4o",
    )

    # Step 2: Creazione del vector store per la knowledge base ESG
    vector_store = client.vector_stores.create(name="ESG Advisor Italia - Knowledge Base")

    # Caricamento dei file: prima su OpenAI Files, poi nel vector store
    # (upload diretto senza polling bloccante)
    file_paths = ["./kb/esg_frameworks.txt", "./kb/esg_regulations.txt"]
    for path in file_paths:
        with open(path, "rb") as f:
            uploaded = client.files.create(file=f, purpose="assistants")
            client.vector_stores.files.create(
                vector_store_id=vector_store.id,
                file_id=uploaded.id,
            )
            print(f"File caricato: {path} → {uploaded.id}")

    # Step 3: Collegamento del vector store all'assistente
    assistant = client.beta.assistants.update(
        assistant_id=assistant.id,
        tool_resources={"file_search": {"vector_store_ids": [vector_store.id]}},
    )

    return assistant


if __name__ == "__main__":
    assistant = create_new_assistant()
    print("\n\n\nAssistant ID:", assistant.id, "\n\n\n")
