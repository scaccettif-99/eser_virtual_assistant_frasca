from dataclasses import dataclass
from typing import Optional
import json
import resend
from openai import OpenAI


@dataclass
class Message:
    """Rappresenta un messaggio nella chat con ruolo e contenuto."""

    role: str
    content: str


class ChatLogic:
    """
    Gestisce la logica della chat con l'assistente ESG Aurora.
    Responsabilità:
    - Gestione dei thread di conversazione OpenAI
    - Processamento dei messaggi
    - Esecuzione dei tool calls (send_email, generate_report_outline)
    - Invio email tramite Resend
    """

    def __init__(self, openai_key: str, resend_key: str, assistant_id: str):
        self.client = OpenAI(api_key=openai_key)
        resend.api_key = resend_key
        self.assistant_id = assistant_id
        self.thread_id = None

    def initialize_thread(self) -> str:
        """Crea un nuovo thread di conversazione se non ne esiste già uno."""
        if not self.thread_id:
            thread = self.client.beta.threads.create()
            self.thread_id = thread.id
        return self.thread_id

    def send_email(self, name: str, email: str, company_summary: str) -> str:
        """
        Invia un'email di riepilogo con le indicazioni ESG personalizzate.

        Parametri:
        - name: Nome del contatto o dell'azienda
        - email: Indirizzo email del destinatario
        - company_summary: Riepilogo delle indicazioni ESG discusse nella chat
        """
        try:
            r = resend.Emails.send(
                {
                    "from": "onboarding@resend.dev",
                    "to": email,
                    "subject": f"ESG Advisor Italia – Indicazioni personalizzate per {name}",
                    "html": f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 24px; border: 1px solid #e0e0e0; border-radius: 8px;">
                    <h2 style="color: #2e7d32;">ESG Advisor Italia</h2>
                    <p>Gentile <strong>{name}</strong>,</p>
                    <p>Grazie per aver utilizzato il nostro servizio di consulenza ESG.</p>
                    <p>Di seguito trovi un riepilogo delle indicazioni personalizzate
                    elaborate da Aurora, la nostra assistente virtuale ESG:</p>
                    <div style="background-color: #f1f8e9; padding: 16px; border-left: 4px solid #66bb6a; border-radius: 4px; margin: 16px 0;">
                        <p style="margin: 0; white-space: pre-line;">{company_summary}</p>
                    </div>
                    <p>Per approfondire il percorso ESG della tua azienda o per una consulenza
                    dedicata, contattaci a <a href="mailto:consulenza@esgadvisor.it">consulenza@esgadvisor.it</a>.</p>
                    <br/>
                    <p>Cordiali saluti,</p>
                    <p><strong>Aurora – ESG Advisor Italia</strong><br/>
                    <span style="color: #666;">Verso un futuro sostenibile, passo dopo passo.</span></p>
                </div>
                """,
                }
            )
            return "Email inviata con successo."
        except Exception as e:
            return f"Errore nell'invio dell'email: {str(e)}"

    def generate_report_outline(
        self,
        company_name: str,
        sector: str,
        company_size: str,
        is_listed: bool,
        primary_framework: str,
        esg_maturity: str,
    ) -> str:
        """
        Genera una bozza strutturata del report ESG personalizzato.
        La struttura viene adattata in base alle caratteristiche dell'azienda.

        Ritorna una stringa in formato testo con l'indice commentato del report.
        """

        # Sezioni base sempre presenti
        sections = [
            "1. Lettera agli Stakeholder (CEO / CdA)",
            "2. Profilo Aziendale e Modello di Business",
            "3. Governance della Sostenibilità",
            "   - Struttura del CdA e supervisione ESG",
            "   - Politiche e codice etico",
            "   - Gestione dei rischi ESG",
        ]

        # Sezione materialità
        if primary_framework in ["CSRD/ESRS", "GRI"]:
            sections.append("4. Analisi di Materialità")
            if primary_framework == "CSRD/ESRS":
                sections.append("   - Doppia materialità (impatti, rischi e opportunità)")
            else:
                sections.append("   - Matrice di materialità con stakeholder engagement")

        # Sezioni ambientali
        env_section_num = 5
        sections.append(f"{env_section_num}. Performance Ambientale")
        if sector in ["energia", "manifattura", "costruzioni", "trasporti"]:
            sections.append(f"   - Emissioni GHG Scope 1, 2 e 3 (priorità alta)")
            sections.append(f"   - Piano di transizione energetica e obiettivi SBTi")
        else:
            sections.append(f"   - Emissioni GHG Scope 1 e 2 (+ Scope 3 se rilevante)")
        sections.append(f"   - Consumo energetico e quota rinnovabili")
        sections.append(f"   - Gestione acqua e rifiuti")
        if sector in ["agri-food", "costruzioni", "energia"]:
            sections.append(f"   - Biodiversità e uso del territorio")

        # Sezioni sociali
        sections.append(f"{env_section_num + 1}. Performance Sociale")
        sections.append(f"   - Forza lavoro: occupazione, diversità, formazione, sicurezza")
        if company_size in ["media", "grande"]:
            sections.append(f"   - Catena di fornitura responsabile (CSDDD readiness)")
        sections.append(f"   - Relazioni con la comunità e impatto locale")

        # Sezione governance
        sections.append(f"{env_section_num + 2}. Governance e Condotta Aziendale")
        sections.append(f"   - Anticorruzione e pratiche etiche")
        sections.append(f"   - Trasparenza fiscale")
        sections.append(f"   - Protezione dei dati e cybersecurity")

        # Sezione normativa
        sections.append(f"{env_section_num + 3}. Conformità Normativa")
        if primary_framework == "CSRD/ESRS":
            sections.append(f"   - Allineamento agli ESRS (con tabella di corrispondenza)")
            sections.append(f"   - Disclosure Tassonomia EU (fatturato, CapEx, OpEx allineati)")
        elif primary_framework == "GRI":
            sections.append(f"   - Indice dei contenuti GRI Standards")

        # Sezione tassonomia per grandi imprese
        if company_size == "grande" or is_listed:
            sections.append(f"   - KPI Tassonomia Europea")

        # Sezione obiettivi e SDGs
        sections.append(f"{env_section_num + 4}. Obiettivi e Piani Futuri")
        sections.append(f"   - Target ESG a breve e lungo termine (SMART)")
        sections.append(f"   - Allineamento agli SDGs delle Nazioni Unite")
        sections.append(f"   - Piano di miglioramento continuo")

        # Appendici
        sections.append(f"{env_section_num + 5}. Appendici")
        sections.append(f"   - Metodologia di raccolta dati")
        sections.append(f"   - Perimetro di rendicontazione")
        if company_size in ["media", "grande"] or is_listed:
            sections.append(f"   - Nota dell'Assurance provider (verifica esterna)")
        sections.append(f"   - Glossario e note metodologiche")

        # Nota sul framework
        framework_note = {
            "CSRD/ESRS": "⚠️  Standard obbligatorio: segui gli ESRS pubblicati in GUUE (Regolamento delegato 2023/2772).",
            "GRI": "ℹ️  Segui i GRI Standards 2021 per massima credibilità internazionale.",
            "VSME": "ℹ️  Usa il VSME Standard EFRAG per PMI: struttura semplificata ma riconosciuta.",
            "SASB": "ℹ️  Integra le metriche SASB specifiche per il tuo settore.",
            "TCFD": "ℹ️  Includi la scenario analysis climatica (1.5°C, 2°C, 4°C) per i 4 pilastri TCFD.",
            "CDP": "ℹ️  Il questionario CDP ha struttura proprietaria; questo indice è un pre-work utile.",
        }.get(primary_framework, "")

        maturity_note = {
            "iniziale": "🌱 Maturità iniziale: concentrati su dati di baseline, policy e obiettivi di primo step.",
            "intermedia": "🌿 Maturità intermedia: consolida i KPI esistenti e avvia l'assurance esterna.",
            "avanzata": "🌳 Maturità avanzata: integra scenario analysis, SBTi e reporting integrato (<IR>).",
        }.get(esg_maturity, "")

        outline = f"""
╔══════════════════════════════════════════════════════════════════╗
║     BOZZA REPORT ESG PERSONALIZZATO – {company_name.upper()[:30]}
║     Framework: {primary_framework} | Settore: {sector} | Dimensione: {company_size}
╚══════════════════════════════════════════════════════════════════╝

{framework_note}
{maturity_note}

INDICE DEL REPORT SUGGERITO:
{'=' * 60}
""" + "\n".join(sections) + f"""

{'=' * 60}
Note: Questo indice è una bozza personalizzata da affinare con il tuo team
ESG e, per le aziende soggette a CSRD, con un revisore esterno accreditato.
"""

        return outline

    def handle_function_calls(self, run, thread_id: str):
        """
        Esegue i tool calls richiesti dall'assistente (send_email, generate_report_outline).

        Parametri:
        - run: Oggetto run corrente con le azioni richieste
        - thread_id: ID del thread di conversazione
        """
        tool_calls = run.required_action.submit_tool_outputs.tool_calls
        tool_outputs = []

        for tool in tool_calls:
            function_name = tool.function.name
            function_args = json.loads(tool.function.arguments)

            if function_name == "send_email":
                output = self.send_email(**function_args)
            elif function_name == "generate_report_outline":
                output = self.generate_report_outline(**function_args)
            else:
                output = f"Funzione sconosciuta: {function_name}"

            tool_outputs.append({"tool_call_id": tool.id, "output": output})

        print("*" * 80)
        print("DEBUG - Tool outputs:")
        print("*" * 80)
        print(tool_outputs)
        print("*" * 80)

        if tool_outputs:
            try:
                return self.client.beta.threads.runs.submit_tool_outputs_and_poll(
                    thread_id=thread_id, run_id=run.id, tool_outputs=tool_outputs
                )
            except Exception as e:
                print(f"Errore nell'invio dei tool outputs: {e}")
                return None

    def process_message(self, user_message: str) -> Optional[str]:
        """
        Elabora un messaggio dell'utente e restituisce la risposta di Aurora.

        Flusso:
        1. Inizializzazione del thread (se nuovo)
        2. Invio del messaggio al thread
        3. Avvio del run con l'assistente
        4. Gestione dei tool calls se richiesti
        5. Restituzione della risposta finale

        Parametri:
        - user_message: Testo del messaggio dell'utente

        Ritorna:
        - Risposta dell'assistente come stringa, o None in caso di errore
        """
        thread_id = self.initialize_thread()

        self.client.beta.threads.messages.create(
            thread_id=thread_id, role="user", content=user_message
        )

        run = self.client.beta.threads.runs.create_and_poll(
            thread_id=thread_id, assistant_id=self.assistant_id
        )

        while run.status != "completed":
            # STATI POSSIBILI:
            # "queued" / "in_progress" → in attesa o in elaborazione
            # "completed" → elaborazione terminata
            # "requires_action" → l'AI richiede l'esecuzione di un tool
            # "failed" → errore nell'elaborazione

            run = self.client.beta.threads.runs.retrieve(
                thread_id=thread_id, run_id=run.id
            )

            if run.status == "requires_action":
                run = self.handle_function_calls(run, thread_id)
                if not run:
                    return None

        messages = self.client.beta.threads.messages.list(thread_id=thread_id)
        for message in messages.data:
            if message.run_id == run.id and message.role == "assistant":
                return message.content[0].text.value

        return None

    def fetch_messages(self, thread_id: str):
        """Recupera tutti i messaggi di un thread."""
        return self.client.beta.threads.messages.list(thread_id=thread_id)
