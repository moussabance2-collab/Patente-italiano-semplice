import json
import re
import streamlit as st


# ============================================================
# CONFIGURAZIONE
# ============================================================

st.set_page_config(
    page_title="Patente B - Italiano Facile",
    page_icon="🚗",
    layout="centered"
)

st.title("🚗 Patente B – Italiano Facile")
st.caption(
    "Impara il Codice della Strada con parole semplici "
    "e spiegazioni adatte ai livelli A1 e A2."
)


# ============================================================
# GLOSSARIO A1 / A2
# ============================================================

GLOSSARIO_A1_A2 = {
    "In prossimità": {
        "semplice": "Vuol dire vicino a un posto.",
        "tecnico": "Indica una zona vicina a un determinato luogo."
    },
    "Sorpasso": {
        "semplice": (
            "È una manovra in cui superi un altro veicolo, "
            "un animale o un pedone che si trova davanti a te "
            "e va nella tua stessa direzione."
        ),
        "tecnico": (
            "Manovra con cui un conducente supera veicoli, "
            "animali o pedoni che procedono nella stessa direzione, "
            "spostandosi lateralmente e rispettando le condizioni "
            "previste dal Codice della Strada."
        )
    },
    "Fermata": {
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
        )
    },
    "Sosta": {
        "semplice": (
            "Lasci il veicolo fermo per un periodo di tempo. "
            "Puoi anche allontanarti dal veicolo."
        ),
        "tecnico": (
            "Sospensione della marcia del veicolo protratta nel tempo, "
            "con possibilità per il conducente di allontanarsi."
        )
    },
    "Arresto": {
        "semplice": (
            "Il veicolo si ferma perché lo richiedono il traffico "
            "o una situazione della strada. Per esempio, quando "
            "la fila di auto davanti a te si ferma."
        ),
        "tecnico": (
            "Interruzione della marcia del veicolo dovuta a esigenze "
            "della circolazione."
        )
    },
    "Carreggiata": {
        "semplice": (
            "È la parte della strada dove passano normalmente "
            "auto, moto e altri veicoli."
        ),
        "tecnico": (
            "Parte della strada destinata allo scorrimento dei veicoli."
        )
    },
    "Intersezione": {
        "semplice": (
            "È un punto dove due o più strade si incontrano. "
            "In parole semplici: un incrocio."
        ),
        "tecnico": (
            "Area comune a più strade che si incontrano o si incrociano."
        )
    },
    "Dare la precedenza": {
        "semplice": (
            "Devi lasciare passare prima gli altri veicoli "
            "quando hanno la precedenza."
        ),
        "tecnico": (
            "Obbligo di consentire il passaggio agli utenti "
            "che hanno diritto di precedenza."
        )
    },
    "Salvo diversa segnalazione": {
        "semplice": (
            "La regola vale, ma può esserci un'indicazione diversa "
            "data dalla segnaletica o da un agente del traffico."
        ),
        "tecnico": (
            "La disposizione si applica in assenza di indicazioni "
            "diverse, nel rispetto delle regole di prevalenza tra "
            "ordini degli agenti, segnalazioni semaforiche e altri "
            "segnali stradali."
        )
    },
    "Conducente": {
        "semplice": "È la persona che guida il veicolo.",
        "tecnico": "È il soggetto che conduce il veicolo."
    },
    "Moderare la velocità": {
        "semplice": "Vuol dire rallentare.",
        "tecnico": "Ridurre la velocità del veicolo."
    },
    "Eccetto": {
        "semplice": "Vuol dire tranne.",
        "tecnico": "Indica un'esclusione dalla regola generale."
    },
    "Esclusivamente": {
        "semplice": "Vuol dire soltanto o solo.",
        "tecnico": "Indica che una cosa è ammessa solo in quel caso."
    },
    "Veicolo a motore": {
        "semplice": "È un mezzo che ha un motore, come un'auto o una moto.",
        "tecnico": "Veicolo dotato di motore per la propria propulsione."
    }
}


# ============================================================
# SOSTITUZIONI LOCALI
# ============================================================

SOSTITUZIONI_SEMPLICI = [
    (
        r"\bsalvo diversa segnalazione\b",
        "a meno che la segnaletica o un agente del traffico "
        "non indichi diversamente"
    ),
    (
        r"\bsalvo diversa indicazione\b",
        "a meno che un'indicazione non dica il contrario"
    ),
    (r"\bnon è consentito\b", "non è permesso"),
    (r"\bnon sono consentiti\b", "non sono permessi"),
    (r"\bè consentito\b", "è permesso"),
    (r"\bsono consentiti\b", "sono permessi"),
    (r"\besclusivamente\b", "solo"),
    (r"\beccetto\b", "tranne"),
    (r"\bin prossimità di\b", "vicino a"),
    (r"\bin prossimità\b", "vicino"),
    (r"\bin corrispondenza di\b", "all'altezza di"),
    (r"\bprotratta nel tempo\b", "che dura per un certo tempo"),
    (r"\bsospensione della marcia\b", "fermata del veicolo"),
    (
        r"\binterruzione della marcia\b",
        "fermata del veicolo dovuta alle esigenze del traffico"
    ),
    (r"\bmoderare la velocità\b", "rallentare"),
    (r"\bprocede\b", "va avanti"),
    (r"\btransita\b", "passa"),
    (r"\bintersezione\b", "incrocio"),
    (
        r"\bcarreggiata\b",
        "parte della strada dove passano i veicoli"
    ),
    (r"\bil conducente\b", "la persona che guida"),
    (r"\bla conducente\b", "la persona che guida"),
    (r"\bconducente\b", "persona che guida"),
    (
        r"\bveicolo a motore\b",
        "mezzo con un motore, come un'auto o una moto"
    ),
    (r"\bdare la precedenza\b", "lasciare passare prima gli altri"),
]


def semplifica_frase_locale(testo):
    """Semplificazione di base senza usare servizi esterni."""

    risultato = testo

    for pattern, sostituzione in SOSTITUZIONI_SEMPLICI:
        risultato = re.sub(
            pattern,
            sostituzione,
            risultato,
            flags=re.IGNORECASE
        )

    return risultato


# ============================================================
# RICERCA DEI TERMINI TECNICI
# ============================================================

def trova_termini_nel_testo(testo):
    trovati = []

    for termine in GLOSSARIO_A1_A2:
        if re.search(
            r"\b" + re.escape(termine) + r"\b",
            testo,
            flags=re.IGNORECASE
        ):
            trovati.append(termine)

    return trovati


# ============================================================
# PROMPT PER GEMINI E CHATGPT
# ============================================================

def crea_prompt(testo, livello):
    return f"""
Sei un insegnante esperto del Codice della Strada italiano.

Devi aiutare una persona che studia per la patente B e che
conosce poco la lingua italiana.

LIVELLO DI COMPRENSIONE: {livello}

OBIETTIVO:
Riscrivi il testo usando un italiano molto semplice,
adatto al livello {livello} del Quadro Comune Europeo.

REGOLE IMPORTANTI:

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
    NON, MAI, SEMPRE, SOLO, ECCETTO, SALVO.
11. Se una domanda contiene una negazione, mantienila.
12. Se una frase può avere più significati, segnalalo.
13. Non trasformare una regola in un consiglio personale.

ATTENZIONE PARTICOLARE:
Nel Codice della Strada, le indicazioni possono arrivare
da diverse fonti.

Non dire che le indicazioni contrarie arrivano soltanto
dai cartelli.

Possono essere rilevanti:
- gli ordini degli agenti del traffico;
- i segnali luminosi, come i semafori;
- gli altri segnali stradali.

Devi rispettare le regole di prevalenza previste dal Codice
della Strada. Non dire che tutte queste indicazioni hanno
la stessa importanza.

Se trovi l'espressione "salvo diversa segnalazione",
spiegala senza limitarla ai soli cartelli.

LIVELLO A1:
Usa parole molto comuni, frasi molto brevi e spiegazioni
concrete. Evita espressioni astratte.

LIVELLO A2:
Usa parole semplici e frasi brevi. Puoi spiegare concetti
un po' più complessi, ma senza usare un linguaggio giuridico
difficile.

TESTO ORIGINALE:
{testo}

Rispondi ESCLUSIVAMENTE con un oggetto JSON valido.
Non aggiungere testo prima o dopo il JSON.

La struttura deve essere:

{{
    "italiano_semplice": "Testo riscritto in italiano semplice",
    "parole_trappola": [
        {{
            "parola": "parola difficile",
            "spiegazione": "significato facile"
        }}
    ],
    "attenzione_a": "Spiega eventuali negazioni, eccezioni o trabocchetti. Se non ci sono, scrivi Nessun trabocchetto particolare.",
    "esempio_pratico": "Un esempio concreto e facile da capire."
}}
"""


# ============================================================
# COLLEGAMENTO AI
# ============================================================

def semplifica_con_ai(testo, provider, api_key, livello):
    """Invia il testo al servizio AI scelto."""

    prompt = crea_prompt(testo, livello)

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
                    temperature=0.2
                )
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
                            "e del Codice della Strada italiano. "
                            "Rispetta rigorosamente il significato "
                            "delle norme."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.2
            )

            contenuto = risposta.choices[0].message.content

        else:
            return None, "Servizio AI non riconosciuto."

        if not contenuto:
            return None, "Il servizio AI non ha restituito una risposta."

        risultato = json.loads(contenuto)

        campi_richiesti = [
            "italiano_semplice",
            "parole_trappola",
            "attenzione_a",
            "esempio_pratico"
        ]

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
        return None, "La risposta del servizio AI non è in formato JSON valido."

    except Exception as errore:
        return None, f"Errore durante la richiesta AI: {errore}"


# ============================================================
# DOMANDE DI ESEMPIO
# ============================================================

DOMANDE_ESEMPIO = [
    {
        "domanda": (
            "In prossimità di un incrocio è necessario "
            "moderare la velocità?"
        ),
        "risposta": True,
        "spiegazione": (
            "Sì. Vicino a un incrocio devi rallentare "
            "e fare attenzione agli altri veicoli."
        )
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
        )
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
        )
    },
    {
        "domanda": (
            "Il semaforo rosso obbliga il conducente a fermarsi?"
        ),
        "risposta": True,
        "spiegazione": (
            "Sì. Con il semaforo rosso devi fermarti "
            "prima della linea di arresto, se presente."
        )
    },
    {
        "domanda": (
            "La parola 'eccetto' significa che la regola "
            "vale per tutti senza esclusioni?"
        ),
        "risposta": False,
        "spiegazione": (
            "No. 'Eccetto' significa 'tranne'. "
            "Indica che ci sono una o più eccezioni."
        )
    },
    {
        "domanda": (
            "Gli ordini degli agenti del traffico devono essere "
            "rispettati anche se sono diversi da un altro segnale?"
        ),
        "risposta": True,
        "spiegazione": (
            "Sì. Gli ordini degli agenti prevalgono sulle altre "
            "segnalazioni stradali, secondo le regole del Codice."
        )
    }
]


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("⚙️ Impostazioni")

livello = st.sidebar.selectbox(
    "Livello di italiano",
    ["A1 - Principiante", "A2 - Base"],
    index=0
)

livello_ai = "A1" if livello.startswith("A1") else "A2"

provider = st.sidebar.selectbox(
    "Scegli il servizio AI",
    ["Nessuno - Solo modalità locale", "Gemini", "ChatGPT"]
)

api_key = ""

if provider == "Gemini":
    api_key = st.sidebar.text_input(
        "Chiave API Gemini",
        type="password",
        help="Inserisci la tua chiave API Google AI Studio."
    )

elif provider == "ChatGPT":
    api_key = st.sidebar.text_input(
        "Chiave API OpenAI",
        type="password",
        help="Inserisci la tua chiave API OpenAI."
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
# FUNZIONE PER MOSTRARE IL GLOSSARIO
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
# TABS PRINCIPALI
# ============================================================

tab_quiz, tab_simplify, tab_glossario = st.tabs(
    [
        "📝 Quiz guidato",
        "🔄 Semplifica una frase",
        "📚 Glossario"
    ]
)


# ============================================================
# TAB 1 - QUIZ GUIDATO
# ============================================================

with tab_quiz:

    st.header("Quiz guidato")

    st.write(
        "Leggi la domanda e scegli se è vera oppure falsa. "
        "Puoi anche chiedere una spiegazione più semplice."
    )

    if "indice_quiz" not in st.session_state:
        st.session_state.indice_quiz = 0

    if "risposte_quiz" not in st.session_state:
        st.session_state.risposte_quiz = {}

    indice = st.session_state.indice_quiz

    domanda_corrente = DOMANDE_ESEMPIO[indice]

    st.progress(
        (indice + 1) / len(DOMANDE_ESEMPIO)
    )

    st.caption(
        f"Domanda {indice + 1} di {len(DOMANDE_ESEMPIO)}"
    )

    st.subheader(domanda_corrente["domanda"])

    risposta = st.radio(
        "La risposta è:",
        ["Vero", "Falso"],
        key=f"risposta_{indice}",
        horizontal=True
    )

    if st.button("Controlla risposta", key=f"controlla_{indice}"):

        risposta_utente = risposta == "Vero"

        if risposta_utente == domanda_corrente["risposta"]:
            st.success("✅ Risposta corretta!")
        else:
            st.error("❌ Risposta non corretta.")

        st.info(domanda_corrente["spiegazione"])

        st.session_state.risposte_quiz[indice] = (
            risposta_utente == domanda_corrente["risposta"]
        )

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "⬅️ Domanda precedente",
            disabled=(indice == 0)
        ):
            st.session_state.indice_quiz -= 1
            st.rerun()

    with col2:
        if st.button(
            "Domanda successiva ➡️",
            disabled=(indice == len(DOMANDE_ESEMPIO) - 1)
        ):
            st.session_state.indice_quiz += 1
            st.rerun()

    if st.button("Ricomincia il quiz"):
        st.session_state.indice_quiz = 0
        st.session_state.risposte_quiz = {}
        st.rerun()

    if len(st.session_state.risposte_quiz) == len(DOMANDE_ESEMPIO):

        corrette = sum(
            st.session_state.risposte_quiz.values()
        )

        st.divider()
        st.subheader("Risultato finale")

        st.metric(
            "Risposte corrette",
            f"{corrette}/{len(DOMANDE_ESEMPIO)}"
        )

    st.divider()

    st.subheader("Vuoi semplificare questa domanda?")

    if st.button("Semplifica la domanda del quiz"):

        testo_quiz = domanda_corrente["domanda"]

        if provider == "Nessuno - Solo modalità locale":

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
                    livello_ai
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
# TAB 2 - SEMPLIFICA UNA FRASE
# ============================================================

with tab_simplify:

    st.header("Semplifica una frase")

    st.write(
        "Incolla una domanda o una frase del Codice della Strada. "
        "L'app ti aiuterà a capirla."
    )

    testo_utente = st.text_area(
        "Inserisci qui la domanda originale:",
        height=160,
        placeholder=(
            "Esempio: In prossimità di un'intersezione "
            "il conducente deve moderare la velocità?"
        )
    )

    if st.button("Semplifica il testo", type="primary"):

        if not testo_utente.strip():

            st.warning("Prima inserisci una frase.")

        elif provider == "Nessuno - Solo modalità locale":

            risultato_locale = semplifica_frase_locale(testo_utente)

            st.subheader("Versione semplificata")
            st.write(risultato_locale)

            st.caption(
                "Questa è una semplificazione automatica di base. "
                "Non sostituisce una spiegazione completa."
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
                    livello_ai
                )

            if errore:

                st.error(errore)

            else:

                st.subheader("Versione in italiano semplice")

                st.success(risultato_ai["italiano_semplice"])

                st.divider()

                st.subheader("📖 Parole difficili")

                parole = risultato_ai["parole_trappola"]

                if parole:

                    for parola in parole:

                        with st.expander(
                            parola.get("parola", "Parola")
                        ):
                            st.write(
                                parola.get("spiegazione", "")
                            )

                else:
                    st.write("Non ci sono parole difficili da spiegare.")

                st.divider()

                st.subheader("⚠️ Attenzione a")
                st.write(risultato_ai["attenzione_a"])

                st.divider()

                st.subheader("🚘 Esempio pratico")
                st.write(risultato_ai["esempio_pratico"])

                st.divider()

                st.subheader("📚 Glossario collegato")

                termini = trova_termini_nel_testo(testo_utente)
                mostra_glossario(termini)

                st.info(
                    "Confronta sempre questa spiegazione con "
                    "il testo originale del Codice della Strada."
                )


# ============================================================
# TAB 3 - GLOSSARIO
# ============================================================

with tab_glossario:

    st.header("Glossario del Codice della Strada")

    st.write(
        "Qui trovi alcune parole difficili spiegate "
        "con un italiano semplice."
    )

    ricerca = st.text_input(
        "Cerca una parola:",
        placeholder="Esempio: precedenza"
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
# AVVISO FINALE
# ============================================================

st.divider()

st.caption(
    "⚠️ Questa applicazione è uno strumento di supporto "
    "allo studio. Le semplificazioni non sostituiscono "
    "il testo ufficiale del Codice della Strada, "
    "il manuale di teoria o le spiegazioni dell'insegnante."
)
