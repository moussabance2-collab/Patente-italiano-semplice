import json
import re
import streamlit as st


# ============================================================
# configurazione
# ============================================================

st.set_page_config(
    page_title="Patente B - Italiano Facile",
    page_icon="🚗",
    layout="centered",
)

st.title("🚗 Patente B – italiano facile")
st.caption(
    "Impara il codice della strada con parole semplici "
    "e spiegazioni adatte ai livelli A1 e A2."
)


# ============================================================
# glossario A1 / A2 esteso
# ============================================================

GLOSSARIO_A1_A2 = {
    "in prossimità": {
        "semplice": "Vuol dire vicino a un posto.",
        "tecnico": "Indica una zona vicina a un determinato luogo.",
    },
    "in corrispondenza": {
        "semplice": "Vuol dire proprio all'altezza di quel punto o segnale.",
        "tecnico": "Indica la posizione esatta all'altezza di un elemento stradale o di una segnalazione.",
    },
    "sorpasso": {
        "semplice": (
            "È una manovra in cui superi un altro veicolo, "
            "un animale o un pedone che si trova davanti a te "
            "e va nella tua stessa direzione."
        ),
        "tecnico": (
            "Manovra con cui un conducente supera veicoli, "
            "animali o pedoni che procedono nella stessa direzione, "
            "spostandosi lateralmente e rispettando le condizioni "
            "previste dal codice della strada."
        ),
    },
    "fermata": {
        "semplice": (
            "Fermi il veicolo per poco tempo. Per esempio, "
            "per far salire o scendere una persona. "
            "Devi restare pronto a ripartire."
        ),
        "tecnico": (
            "Sospensione temporanea della marcia, anche in un luogo "
            "dove la sosta è vietata, per esigenze della circolazione "
            "o per far salire o scendere persone o per altre esigenze "
            "previste dalla legge, con il conducente presente e pronto "
            "a ripartire."
        ),
    },
    "sosta": {
        "semplice": (
            "Lasci il veicolo fermo per un periodo di tempo. "
            "Puoi anche allontanarti dal veicolo."
        ),
        "tecnico": (
            "Sospensione della marcia del veicolo protratta nel tempo, "
            "con possibilità per il conducente di allontanarsi."
        ),
    },
    "arresto": {
        "semplice": (
            "Il veicolo si ferma perché lo richiedono il traffico "
            "o una situazione della strada. Per esempio, quando "
            "la fila di auto davanti a te si ferma."
        ),
        "tecnico": (
            "Interruzione della marcia del veicolo dovuta a esigenze "
            "della circolazione."
        ),
    },
    "carreggiata": {
        "semplice": (
            "È la parte della strada dove passano normalmente "
            "auto, moto e altri veicoli."
        ),
        "tecnico": (
            "Parte della strada destinata allo scorrimento dei veicoli."
        ),
    },
    "corsia": {
        "semplice": (
            "È una striscia o parte della carreggiata larga abbastanza "
            "per far passare una sola fila di veicoli."
        ),
        "tecnico": (
            "Parte longitudinale della strada normalmente atta a permettere "
            "il transito di una sola fila di veicoli."
        ),
    },
    "banchina": {
        "semplice": (
            "È la parte della strada vicina al bordo della carreggiata, "
            "fuori da dove passano di solito le auto."
        ),
        "tecnico": (
            "Parte della strada compresa tra il margine della carreggiata "
            "e il fosso, il ciglio, la cunetta o altro limite."
        ),
    },
    "marciapiede": {
        "semplice": (
            "È il pezzo di strada rialzato dove camminano i pedoni. "
            "Di solito le auto non ci possono andare."
        ),
        "tecnico": (
            "Parte della strada, rialzata o altrimenti delimitata "
            "e protetta, destinata ai pedoni."
        ),
    },
    "intersezione": {
        "semplice": (
            "È un punto dove due o più strade si incontrano. "
            "In parole semplici: un incrocio."
        ),
        "tecnico": (
            "Area comune a più strade che si incontrano o si incrociano."
        ),
    },
    "dare la precedenza": {
        "semplice": (
            "Devi lasciare passare prima gli altri veicoli "
            "quando hanno la precedenza."
        ),
        "tecnico": (
            "Obbligo di consentire il passaggio agli utenti "
            "che hanno diritto di precedenza."
        ),
    },
    "prevalenza": {
        "semplice": (
            "Vuol dire che una regola o un ordine conta di più "
            "e viene prima di un altro."
        ),
        "tecnico": (
            "Criterio per cui una indicazione o regola prevale su un'altra "
            "in caso di contrasto o sovrapposizione."
        ),
    },
    "salvo diversa segnalazione": {
        "semplice": (
            "La regola vale, ma può esserci un'indicazione diversa "
            "data dalla segnaletica o da un agente del traffico."
        ),
        "tecnico": (
            "La disposizione si applica in assenza di indicazioni "
            "diverse, nel rispetto delle regole di prevalenza tra "
            "ordini degli agenti, segnalazioni semaforiche e altri "
            "segnali stradali."
        ),
    },
    "conducente": {
        "semplice": "È la persona che guida il veicolo.",
        "tecnico": "È il soggetto che conduce il veicolo.",
    },
    "moderare la velocità": {
        "semplice": "Vuol dire rallentare.",
        "tecnico": "Ridurre la velocità del veicolo.",
    },
    "eccetto": {
        "semplice": "Vuol dire tranne.",
        "tecnico": "Indica un'esclusione dalla regola generale.",
    },
    "esclusivamente": {
        "semplice": "Vuol dire soltanto o solo.",
        "tecnico": "Indica che una cosa è ammessa solo in quel caso.",
    },
    "veicolo": {
        "semplice": (
            "È qualunque mezzo che si muove sulla strada, "
            "con o senza motore, guidato da persone o trainato."
        ),
        "tecnico": (
            "Macchina di qualsiasi specie destinata a circolare "
            "su strada, guidata dall'uomo."
        ),
    },
    "veicolo a motore": {
        "semplice": "È un mezzo che ha un motore, come un'auto o una moto.",
        "tecnico": "Veicolo dotato di motore per la propria propulsione.",
    },
    "ciclomotore": {
        "semplice": (
            "È un mezzo a due o tre ruote con un motore piccolo "
            "(fino a 50 cc o potenza limitata) e velocità limitata."
        ),
        "tecnico": (
            "Veicolo a due o tre ruote con motore di cilindrata non superiore "
            "a 50 cm³ (se termico) e velocità massima fino a 45 km/h."
        ),
    },
    "autoveicolo": {
        "semplice": (
            "È un veicolo a motore con almeno quattro ruote, "
            "come un'auto, un autobus o un camion."
        ),
        "tecnico": (
            "Veicolo a motore con almeno quattro ruote, esclusi i motoveicoli."
        ),
    },
    "rimorchio": {
        "semplice": (
            "È un veicolo senza motore fatto per essere agganciato "
            "e trainato da un veicolo a motore."
        ),
        "tecnico": (
            "Veicolo destinato ad essere trainato da autoveicoli, "
            "filoveicoli o macchine agricole/operatrici."
        ),
    },
    "passaggio a livello": {
        "semplice": (
            "È il punto in cui la strada incrocia i binari del treno."
        ),
        "tecnico": (
            "Attraversamento a raso tra una o più strade e una linea ferroviaria."
        ),
    },
    "dosso": {
        "semplice": (
            "È una gobba o salita-discesa sulla strada; se è ripido "
            "può impedire di vedere chi arriva dall'altra parte."
        ),
        "tecnico": (
            "Tratto di strada con variazione di pendenza che può limitare "
            "la visibilità."
        ),
    },
    "senso unico": {
        "semplice": (
            "Vuol dire che i veicoli possono andare in una sola direzione."
        ),
        "tecnico": (
            "Circolazione consentita in un solo senso di marcia."
        ),
    },
    "doppio senso": {
        "semplice": (
            "Vuol dire che i veicoli possono andare in entrambe le direzioni "
            "(andata e ritorno)."
        ),
        "tecnico": (
            "Circolazione consentita nei due sensi di marcia."
        ),
    },
    "contromano": {
        "semplice": (
            "Vuol dire andare nella direzione vietata o opposta "
            "a quella consentita sulla strada."
        ),
        "tecnico": (
            "Marcia in senso contrario a quello consentito o stabilito."
        ),
    },
    "immissione": {
        "semplice": (
            "È quando entri in una strada o in un flusso di traffico "
            "da un'altra strada o da un'area laterale."
        ),
        "tecnico": (
            "Manovra con cui un veicolo entra in una corrente di traffico "
            "o su altra strada."
        ),
    },
    "svolta": {
        "semplice": (
            "È quando cambi direzione per andare a destra o a sinistra."
        ),
        "tecnico": (
            "Manovra di cambiamento di direzione verso destra o verso sinistra."
        ),
    },
    "obbligo": {
        "semplice": (
            "È una cosa che devi fare per forza secondo la regola "
            "o il segnale."
        ),
        "tecnico": (
            "Prescrizione che impone un determinato comportamento "
            "o una specifica manovra."
        ),
    },
    "divieto": {
        "semplice": (
            "È una cosa che non puoi fare: è vietata."
        ),
        "tecnico": (
            "Prescrizione che vieta un determinato comportamento, "
            "una manovra o il transito."
        ),
    },
}


# ============================================================
# sostituzioni locali
# ============================================================

SOSTITUZIONI_SEMPLICI = [
    (
        r"\bsalvo diversa segnalazione\b",
        "a meno che la segnaletica o un agente del traffico "
        "non indichi diversamente",
    ),
    (
        r"\bsalvo diversa indicazione\b",
        "a meno che un'indicazione non dica il contrario",
    ),
    (r"\bnon è consentito\b", "non è permesso"),
    (r"\bnon sono consentiti\b", "non sono permessi"),
    (r"\bnon è vietato\b", "è permesso"),
    (r"\bnon sono vietati\b", "sono permessi"),
    (r"\bè consentito\b", "è permesso"),
    (r"\bsono consentiti\b", "sono permessi"),
    (r"\bè fatto obbligo\b", "è obbligatorio"),
    (r"\bè fatto divieto\b", "è vietato"),
    (r"\besclusivamente\b", "solo"),
    (r"\beccetto\b", "tranne"),
    (r"\bin prossimità di\b", "vicino a"),
    (r"\bin prossimità\b", "vicino"),
    (r"\bin corrispondenza di\b", "all'altezza di"),
    (r"\bin corrispondenza\b", "all'altezza"),
    (r"\bprotratta nel tempo\b", "che dura per un certo tempo"),
    (r"\bsospensione della marcia\b", "fermata del veicolo"),
    (
        r"\binterruzione della marcia\b",
        "fermata del veicolo dovuta alle esigenze del traffico",
    ),
    (r"\bmoderare la velocità\b", "rallentare"),
    (r"\bprocede\b", "va avanti"),
    (r"\bprocedono\b", "vanno avanti"),
    (r"\btransita\b", "passa"),
    (r"\btransitano\b", "passano"),
    (r"\bintersezione\b", "incrocio"),
    (r"\bintersezioni\b", "incroci"),
    (
        r"\bcarreggiata\b",
        "parte della strada dove passano i veicoli",
    ),
    (r"\bil conducente\b", "la persona che guida"),
    (r"\bla conducente\b", "la persona che guida"),
    (r"\bi conducenti\b", "le persone che guidano"),
    (r"\bconducente\b", "persona che guida"),
    (
        r"\bveicolo a motore\b",
        "mezzo con un motore, come un'auto o una moto",
    ),
    (r"\bdare la precedenza\b", "lasciare passare prima gli altri"),
    (r"\bdiritto di precedenza\b", "diritto di passare per primi"),
    (r"\bsenso unico di marcia\b", "una sola direzione"),
    (r"\bdoppio senso di circolazione\b", "andata e ritorno"),
]


def semplifica_frase_locale(testo):
    """Semplificazione di base senza usare servizi esterni."""
    risultato = testo.strip()
    for pattern, sostituzione in SOSTITUZIONI_SEMPLICI:
        risultato = re.sub(
            pattern,
            sostituzione,
            risultato,
            flags=re.IGNORECASE,
        )
    risultato = re.sub(
        r"\s*,\s*(ma|però|mentre|quando|qualora)\b",
        r". \1",
        risultato,
        flags=re.IGNORECASE,
    )
    return risultato


# ============================================================
# ricerca dei termini tecnici
# ============================================================

def trova_termini_nel_testo(testo):
    trovati = []
    for termine in GLOSSARIO_A1_A2:
        if re.search(
            r"\b" + re.escape(termine) + r"\b",
            testo,
            flags=re.IGNORECASE,
        ):
            trovati.append(termine)
    return trovati


# ============================================================
# prompt per gemini e chatgpt
# ============================================================

def crea_prompt(testo, livello):
    return f"""
Sei un insegnante esperto del codice della strada italiano.

Devi aiutare una persona che studia per la patente B e che
conosce poco la lingua italiana.

Livello di comprensione: {livello}

Obiettivo:
Riscrivi il testo usando un italiano molto semplice,
adatto al livello {livello} del quadro comune europeo.

Regole importanti:

1. Usa parole comuni e facili.
2. Scrivi frasi brevi.
3. Esprimi una sola idea per frase, quando possibile.
4. Usa preferibilmente il presente indicativo.
5. Evita parole difficili e costruzioni complicate.
6. Spiega subito le parole tecniche.
7. Non cambiare il significato della regola stradale.
8. Non inventare regole o articoli di legge.
9. Non eliminare condizioni o eccezioni.
10. Fai molta attenzione alle parole:
    non, mai, sempre, solo, eccetto, salvo.
11. Se una domanda contiene una negazione, mantienila.
12. Se una frase può avere più significati, segnalalo.
13. Non trasformare una regola in un consiglio personale.

Attenzione particolare:
Nel codice della strada, le indicazioni possono arrivare
da diverse fonti.

Non dire che le indicazioni contrarie arrivano soltanto
dai cartelli.

Possono essere rilevanti:
- gli ordini degli agenti del traffico;
- i segnali luminosi, come i semafori;
- gli altri segnali stradali.

Devi rispettare le regole di prevalenza previste dal codice
della strada. Non dire che tutte queste indicazioni hanno
la stessa importanza.

Se trovi l'espressione "salvo diversa segnalazione",
spiegala senza limitarla ai soli cartelli.

Livello A1:
Usa parole molto comuni, frasi molto brevi e spiegazioni
concrete. Evita espressioni astratte.

Livello A2:
Usa parole semplici e frasi brevi. Puoi spiegare concetti
un po' più complessi, ma senza usare un linguaggio giuridico
difficile.

Testo originale:
{testo}

Rispondi esclusivamente con un oggetto json valido.
Non aggiungere testo prima o dopo il json.

La struttura deve essere:

{{
    "italiano_semplice": "testo riscritto in italiano semplice",
    "parole_trappola": [
        {{
            "parola": "parola difficile",
            "spiegazione": "significato facile"
        }}
    ],
    "attenzione_a": "spiega eventuali negazioni, eccezioni o trabocchetti. Se non ci sono, scrivi nessun trabocchetto particolare.",
    "esempio_pratico": "un esempio concreto e facile da capire."
}}
"""


def crea_prompt_nuovo_quiz(argomento, livello, domande_esistenti):
    esempi_precedenti = "\n".join(f"- {d}" for d in domande_esistenti[-8:])
    return f"""
Sei un insegnante di scuola guida italiano che prepara studenti stranieri (livello linguistico {livello}) all'esame della patente B.

Crea UNA nuova domanda vero/falso in stile quiz ministeriale italiano sull'argomento: "{argomento}".

Regole importanti:
1. La domanda ("domanda") deve essere formulata nel tipico linguaggio ufficiale dei quiz ministeriali della patente B (con parole come "in prossimità", "è consentito", "conducente", "carreggiata", "salvo diversa segnalazione", ecc.), così lo studente si allena a riconoscerle.
2. Alterna domande vere e domande false in modo realistico e didattico.
3. Non ripetere nessuna di queste domande già usate:
{esempi_precedenti}
4. La spiegazione ("spiegazione") deve essere scritta in italiano molto semplice (livello {livello}), iniziando con "Sì." oppure "No." e spiegando chiaramente il perché senza inventare regole non previste dal codice della strada italiano.

Rispondi esclusivamente con un oggetto json valido, senza testo prima o dopo:
{{
    "domanda": "Testo della domanda del quiz ministeriale",
    "risposta": true,
    "spiegazione": "Spiegazione semplice in livello {livello}"
}}
"""


# ============================================================
# collegamento AI
# ============================================================

def chiama_provider_ai(prompt, provider, api_key, campi_richiesti):
    """Funzione comune per interrogare Gemini o ChatGPT e validare il JSON."""
    try:
        if provider == "Gemini":
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)
            risposta = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.4,
                ),
            )
            contenuto = risposta.text

        elif provider == "ChatGPT":
            from openai import OpenAI

            client = OpenAI(api_key=api_key)
            risposta = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Sei un insegnante di italiano semplice "
                            "e del codice della strada italiano. "
                            "Rispetta rigorosamente il significato "
                            "delle norme."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                response_format={"type": "json_object"},
                temperature=0.4,
            )
            contenuto = risposta.choices[0].message.content

        else:
            return None, "Servizio AI non riconosciuto."

        if not contenuto:
            return None, "Il servizio AI non ha restituito una risposta."

        risultato = json.loads(contenuto)
        for campo in campi_richiesti:
            if campo not in risultato:
                return None, f"La risposta AI non contiene il campo: {campo}"

        return risultato, None

    except ImportError as errore:
        return None, (
            "Manca una libreria necessaria. "
            "Installa i pacchetti indicati nel file requirements.txt. "
            f"Dettaglio: {errore}"
        )
    except json.JSONDecodeError:
        return None, "La risposta del servizio AI non è in formato json valido."
    except Exception as errore:
        return None, f"Errore durante la richiesta AI: {errore}"


def semplifica_con_ai(testo, provider, api_key, livello):
    prompt = crea_prompt(testo, livello)
    campi = [
        "italiano_semplice",
        "parole_trappola",
        "attenzione_a",
        "esempio_pratico",
    ]
    return chiama_provider_ai(prompt, provider, api_key, campi)


def genera_quiz_con_ai(argomento, provider, api_key, livello, domande_esistenti):
    prompt = crea_prompt_nuovo_quiz(argomento, livello, domande_esistenti)
    campi = ["domanda", "risposta", "spiegazione"]
    risultato, errore = chiama_provider_ai(prompt, provider, api_key, campi)
    if errore:
        return None, errore
    if not isinstance(risultato.get("risposta"), bool):
        val = str(risultato.get("risposta", "")).strip().lower()
        risultato["risposta"] = val in ("true", "vero", "1", "sì", "si")
    return risultato, None


# ============================================================
# domande di esempio iniziali
# ============================================================

DOMANDE_INIZIALI = [
    {
        "domanda": (
            "In prossimità di un incrocio è necessario "
            "moderare la velocità?"
        ),
        "risposta": True,
        "spiegazione": (
            "Sì. Vicino a un incrocio devi rallentare "
            "e fare attenzione agli altri veicoli."
        ),
    },
    {
        "domanda": (
            "La fermata permette al conducente di allontanarsi "
            "dal veicolo?"
        ),
        "risposta": False,
        "spiegazione": (
            "No. Durante la fermata il conducente deve restare "
            "presente e pronto a ripartire."
        ),
    },
    {
        "domanda": (
            "La sosta può durare per un periodo di tempo "
            "e il conducente può allontanarsi?"
        ),
        "risposta": True,
        "spiegazione": (
            "Sì. La sosta può durare nel tempo e il conducente "
            "può allontanarsi dal veicolo."
        ),
    },
    {
        "domanda": (
            "Il semaforo rosso obbliga il conducente a fermarsi?"
        ),
        "risposta": True,
        "spiegazione": (
            "Sì. Con il semaforo rosso devi fermarti "
            "prima della linea di arresto, se presente."
        ),
    },
    {
        "domanda": (
            "La parola 'eccetto' significa che la regola "
            "vale per tutti senza esclusioni?"
        ),
        "risposta": False,
        "spiegazione": (
            "No. 'eccetto' significa 'tranne'. "
            "Indica che ci sono una o più eccezioni."
        ),
    },
    {
        "domanda": (
            "Gli ordini degli agenti del traffico devono essere "
            "rispettati anche se sono diversi da un altro segnale?"
        ),
        "risposta": True,
        "spiegazione": (
            "Sì. Gli ordini degli agenti prevalgono sulle altre "
            "segnalazioni stradali, secondo le regole del codice."
        ),
    },
]


# ============================================================
# sidebar
# ============================================================

st.sidebar.title("⚙️ impostazioni")

livello = st.sidebar.selectbox(
    "Livello di italiano",
    ["A1 - principiante", "A2 - base"],
    index=0,
)

livello_ai = "A1" if livello.startswith("A1") else "A2"

provider = st.sidebar.selectbox(
    "Scegli il servizio AI",
    ["Nessuno - solo modalità locale", "Gemini", "ChatGPT"],
)

api_key = ""

if provider == "Gemini":
    api_key = st.sidebar.text_input(
        "Chiave API Gemini",
        type="password",
        help="Inserisci la tua chiave API google AI studio.",
    )
elif provider == "ChatGPT":
    api_key = st.sidebar.text_input(
        "Chiave API OpenAI",
        type="password",
        help="Inserisci la tua chiave API OpenAI.",
    )

st.sidebar.divider()

st.sidebar.info(
    "L'app usa un linguaggio semplice per aiutarti "
    "a comprendere le domande della patente."
)

st.sidebar.caption(
    "Le chiavi API vengono usate per le richieste AI "
    "durante questa sessione."
)


# ============================================================
# funzione per mostrare il glossario
# ============================================================

def mostra_glossario(termini):
    if not termini:
        st.info("Non sono stati trovati termini del glossario.")
        return

    for termine in termini:
        dati = GLOSSARIO_A1_A2[termine]
        with st.expander(f"📘 {termine}"):
            st.write("**Spiegazione facile:**")
            st.write(dati["semplice"])
            with st.expander("Leggi la spiegazione completa"):
                st.write(dati["tecnico"])


# ============================================================
# tabs principali
# ============================================================

tab_quiz, tab_simplify, tab_glossario = st.tabs(
    [
        "📝 quiz guidato",
        "🔄 semplifica una frase",
        "📚 glossario",
    ]
)


# ============================================================
# tab 1 - quiz guidato
# ============================================================

with tab_quiz:
    st.header("Quiz guidato")
    st.write(
        "Leggi la domanda e scegli se è vera oppure falsa. "
        "Puoi anche generare nuove domande con l'AI per allenarti su altri argomenti."
    )

    if "elenco_domande" not in st.session_state:
        st.session_state.elenco_domande = [dict(d) for d in DOMANDE_INIZIALI]

    if "indice_quiz" not in st.session_state:
        st.session_state.indice_quiz = 0

    if "risposte_quiz" not in st.session_state:
        st.session_state.risposte_quiz = {}

    # Sezione per generare nuove domande con l'AI
    with st.expander("✨ Genera una nuova domanda con AI", expanded=False):
        argomento_scelto = st.selectbox(
            "Argomento della domanda:",
            [
                "Tutti gli argomenti della patente B",
                "Precedenze e incroci",
                "Segnaletica stradale e semafori",
                "Sorpasso e distanza di sicurezza",
                "Sosta, fermata e arresto",
                "Limiti di velocità e comportamento",
            ],
        )

        if st.button("Genera nuova domanda", type="primary"):
            if provider == "Nessuno - solo modalità locale":
                st.warning(
                    "Seleziona Gemini o ChatGPT nella barra laterale per generare nuove domande."
                )
            elif not api_key:
                st.warning("Inserisci la chiave API nella barra laterale.")
            else:
                with st.spinner("Sto preparando una nuova domanda..."):
                    domande_testi = [
                        d["domanda"] for d in st.session_state.elenco_domande
                    ]
                    nuova_domanda, errore = genera_quiz_con_ai(
                        argomento_scelto,
                        provider,
                        api_key,
                        livello_ai,
                        domande_testi,
                    )
                if errore:
                    st.error(errore)
                else:
                    st.session_state.elenco_domande.append(nuova_domanda)
                    st.session_state.indice_quiz = (
                        len(st.session_state.elenco_domande) - 1
                    )
                    st.rerun()

    domande = st.session_state.elenco_domande
    indice = st.session_state.indice_quiz
    domanda_corrente = domande[indice]

    st.progress((indice + 1) / len(domande))
    st.caption(f"Domanda {indice + 1} di {len(domande)}")
    st.subheader(domanda_corrente["domanda"])

    risposta = st.radio(
        "La risposta è:",
        ["Vero", "Falso"],
        key=f"risposta_{indice}",
        horizontal=True,
    )

    if st.button("Controlla risposta", key=f"controlla_{indice}"):
        risposta_utente = risposta == "Vero"
        if risposta_utente == domanda_corrente["risposta"]:
            st.success("✅ risposta corretta!")
        else:
            st.error("❌ risposta non corretta.")
        st.info(domanda_corrente["spiegazione"])
        st.session_state.risposte_quiz[indice] = (
            risposta_utente == domanda_corrente["risposta"]
        )

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "⬅️ domanda precedente",
            disabled=(indice == 0),
        ):
            st.session_state.indice_quiz -= 1
            st.rerun()

    with col2:
        if st.button(
            "Domanda successiva ➡️",
            disabled=(indice == len(domande) - 1),
        ):
            st.session_state.indice_quiz += 1
            st.rerun()

    if st.button("Ricomincia il quiz"):
        st.session_state.indice_quiz = 0
        st.session_state.risposte_quiz = {}
        st.rerun()

    if len(st.session_state.risposte_quiz) == len(domande):
        corrette = sum(st.session_state.risposte_quiz.values())
        st.divider()
        st.subheader("Risultato finale")
        st.metric("Risposte corrette", f"{corrette}/{len(domande)}")

    st.divider()
    st.subheader("Vuoi semplificare questa domanda?")

    if st.button("Semplifica la domanda del quiz"):
        testo_quiz = domanda_corrente["domanda"]

        if provider == "Nessuno - solo modalità locale":
            risultato_locale = semplifica_frase_locale(testo_quiz)
            st.markdown("**Domanda in italiano semplice:**")
            st.write(risultato_locale)
            termini = trova_termini_nel_testo(testo_quiz)
            mostra_glossario(termini)

        elif not api_key:
            st.warning("Inserisci la chiave API nella barra laterale.")

        else:
            with st.spinner("Sto semplificando la domanda..."):
                risultato_ai, errore = semplifica_con_ai(
                    testo_quiz,
                    provider,
                    api_key,
                    livello_ai,
                )

            if errore:
                st.error(errore)
            else:
                st.markdown("**Domanda in italiano semplice:**")
                st.write(risultato_ai["italiano_semplice"])

                st.markdown("**Parole difficili:**")
                for parola in risultato_ai["parole_trappola"]:
                    st.write(
                        f"• **{parola.get('parola', '')}**: "
                        f"{parola.get('spiegazione', '')}"
                    )

                st.markdown("**Attenzione a:**")
                st.write(risultato_ai["attenzione_a"])

                st.markdown("**Esempio pratico:**")
                st.write(risultato_ai["esempio_pratico"])


# ============================================================
# tab 2 - semplifica una frase
# ============================================================

with tab_simplify:
    st.header("Semplifica una frase")
    st.write(
        "Incolla o condividi qui una domanda del codice della strada. "
        "Se attivi Gemini o ChatGPT nella barra laterale, "
        "l'app può spiegare anche frasi nuove e complesse."
    )

    testo_iniziale = ""
    if "testo" in st.query_params:
        testo_iniziale = str(st.query_params["testo"])

    testo_utente = st.text_area(
        "Inserisci qui la domanda originale:",
        value=testo_iniziale,
        height=160,
        placeholder=(
            "Esempio: in prossimità di un'intersezione "
            "il conducente deve moderare la velocità?"
        ),
    )

    if st.button("Semplifica il testo", type="primary"):
        if not testo_utente.strip():
            st.warning("Prima inserisci una frase.")

        elif provider == "Nessuno - solo modalità locale":
            risultato_locale = semplifica_frase_locale(testo_utente)
            st.subheader("Versione semplificata")
            st.write(risultato_locale)
            st.caption(
                "Questa è una semplificazione automatica di base. "
                "Per domande nuove o complesse seleziona Gemini o ChatGPT "
                "nella barra laterale."
            )
            st.subheader("Parole da conoscere")
            termini = trova_termini_nel_testo(testo_utente)
            mostra_glossario(termini)

        elif not api_key:
            st.warning(
                "Inserisci la chiave API del servizio scelto "
                "nella barra laterale."
            )

        else:
            with st.spinner(
                f"Sto riscrivendo il testo al livello {livello_ai}..."
            ):
                risultato_ai, errore = semplifica_con_ai(
                    testo_utente,
                    provider,
                    api_key,
                    livello_ai,
                )

            if errore:
                st.error(errore)
            else:
                st.subheader("Versione in italiano semplice")
                st.success(risultato_ai["italiano_semplice"])

                st.divider()
                st.subheader("📖 parole difficili")
                parole = risultato_ai["parole_trappola"]
                if parole:
                    for parola in parole:
                        with st.expander(parola.get("parola", "Parola")):
                            st.write(parola.get("spiegazione", ""))
                else:
                    st.write("Non ci sono parole difficili da spiegare.")

                st.divider()
                st.subheader("⚠️ attenzione a")
                st.write(risultato_ai["attenzione_a"])

                st.divider()
                st.subheader("🚘 esempio pratico")
                st.write(risultato_ai["esempio_pratico"])

                st.divider()
                st.subheader("📚 glossario collegato")
                termini = trova_termini_nel_testo(testo_utente)
                mostra_glossario(termini)

                st.info(
                    "Confronta sempre questa spiegazione con "
                    "il testo originale del codice della strada."
                )


# ============================================================
# tab 3 - glossario
# ============================================================

with tab_glossario:
    st.header("Glossario del codice della strada")
    st.write(
        "Qui trovi le parole del codice della strada spiegate "
        "con un italiano semplice."
    )

    ricerca = st.text_input(
        "Cerca una parola:",
        placeholder="Esempio: precedenza, corsia, dosso",
    )

    termini_disponibili = list(GLOSSARIO_A1_A2.keys())
    if ricerca.strip():
        termini_disponibili = [
            termine
            for termine in termini_disponibili
            if ricerca.lower() in termine.lower()
        ]

    if termini_disponibili:
        for termine in termini_disponibili:
            dati = GLOSSARIO_A1_A2[termine]
            with st.expander(f"📘 {termine}"):
                st.markdown("**Spiegazione facile:**")
                st.write(dati["semplice"])
                with st.expander("Leggi la spiegazione completa"):
                    st.write(dati["tecnico"])
    else:
        st.warning("Nessuna parola trovata.")


# ============================================================
# avviso finale
# ============================================================

st.divider()

st.caption(
    "⚠️ questa applicazione è uno strumento di supporto "
    "allo studio. Le semplificazioni non sostituiscono "
    "il testo ufficiale del codice della strada, "
    "il manuale di teoria o le spiegazioni dell'insegnante."
)
