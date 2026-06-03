### AULAB HACKADEMY - Specializzazione Coding AI

# Esercitazione: Assistente Virtuale ESG
# Aurora – ESG Advisor Italia

## Descrizione Generale dell'Applicazione

L'applicazione è un chatbot intelligente sviluppato come assistente virtuale ESG chiamato **Aurora**.
Utilizza le API di OpenAI e il framework Chainlit per guidare aziende e professionisti
nel complesso mondo del reporting e della compliance ESG (Environmental, Social, Governance).

Aurora aiuta i clienti a:
- Identificare il framework di rendicontazione ESG più adatto alla propria azienda (CSRD/ESRS, GRI, VSME, SASB, TCFD, CDP)
- Comprendere quali obblighi normativi si applicano in base a dimensione, settore e quotazione
- Capire gli impatti positivi di una strategia ESG solida (economici, sociali, ambientali)
- Ottenere una bozza personalizzata dell'indice del report ESG
- Ricevere un riepilogo via email delle indicazioni personalizzate

## Struttura dell'Applicazione

L'applicazione è organizzata in tre file principali:
- `__init__.py`: Punto di ingresso Chainlit, gestisce l'inizializzazione e il flusso della chat
- `chat_logic.py`: Logica principale del chatbot, gestione thread e tool calls
- `create_assistant.py`: Script one-time per la creazione dell'assistente OpenAI con vector store

### Knowledge Base (cartella `kb/`)
- `esg_frameworks.txt`: Framework ESG (GRI, CSRD/ESRS, SASB, TCFD, CDP, Tassonomia EU, VSME)
- `esg_regulations.txt`: Normativa ESG (CSRD, NFRD, D.Lgs. 254/2016, SFDR, CSDDD, Tassonomia EU)

## Tool Disponibili per l'Assistente

### 1. `generate_report_outline`
Genera una bozza strutturata dell'indice del report ESG personalizzato sulla base di:
- Nome e settore dell'azienda
- Dimensione aziendale (micro/piccola/media/grande)
- Quotazione in borsa (sì/no)
- Framework ESG principale consigliato
- Maturità ESG attuale (iniziale/intermedia/avanzata)

### 2. `send_email`
Invia al cliente una email HTML di riepilogo con le indicazioni ESG personalizzate
discusse durante la chat, quando il cliente fornisce il proprio indirizzo email.

### 3. `file_search`
Consente ad Aurora di ricercare informazioni aggiornate nella knowledge base ESG
(framework, normativa, impatti positivi, roadmap implementativa).

## Come Avviare l'Applicazione

### Prima esecuzione (crea l'assistente OpenAI):
```bash
cd esg_assistant
python create_assistant.py
# Copia l'Assistant ID stampato nel file .env come ASSISTANT_ID
```

### Avvio dell'applicazione Chainlit:
```bash
chainlit run esg_assistant/__init__.py -w
```

## Impatti Positivi ESG Trattati da Aurora

| Dimensione | Esempi di Impatto |
|---|---|
| **Economica** | Accesso a green bond, riduzione costi energetici, vantaggio competitivo negli appalti |
| **Sociale** | Attrazione talenti, riduzione infortuni, rafforzamento del brand, SDGs |
| **Ambientale** | Riduzione CO2, risparmio energetico, protezione biodiversità, economia circolare |
