import json
import os
import random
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
    "Studia i quiz della patente B per argomento, in ordine casuale "
    "e con ripasso degli errori — anche senza AI."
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
# archivio domande (carica domande.json se presente + base integrata)
# ============================================================

DOMANDE_BASE = [
    # --- Strada e veicoli ---
    {
        "argomento": "Strada e veicoli",
        "domanda": "La carreggiata comprende i marciapiedi e le piste ciclabili.",
        "risposta": False,
        "semplice": "La parte dove passano le auto (carreggiata) include anche marciapiedi e piste ciclabili?",
        "spiegazione": "No. La carreggiata è solo la parte della strada dove passano i veicoli. Marciapiedi e piste ciclabili fanno parte della 'strada', ma non della carreggiata.",
    },
    {
        "argomento": "Strada e veicoli",
        "domanda": "La corsia può essere destinata alla normale marcia dei veicoli oppure al sorpasso.",
        "risposta": True,
        "semplice": "Una corsia può servire per guidare normalmente oppure per sorpassare?",
        "spiegazione": "Sì. Una carreggiata può avere più corsie: alcune per la marcia normale, altre per il sorpasso o per svoltare.",
    },
    {
        "argomento": "Strada e veicoli",
        "domanda": "I ciclomotori sono considerati autoveicoli.",
        "risposta": False,
        "semplice": "I motorini (ciclomotori) sono considerati come le auto (autoveicoli)?",
        "spiegazione": "No. Gli autoveicoli hanno almeno quattro ruote; i ciclomotori hanno due o tre ruote e motore piccolo (fino a 50 cc).",
    },
    {
        "argomento": "Strada e veicoli",
        "domanda": "La banchina è una parte della strada posta al di fuori della carreggiata.",
        "risposta": True,
        "semplice": "La banchina si trova fuori dalla parte dove passano normalmente le auto?",
        "spiegazione": "Sì. La banchina sta accanto al bordo della carreggiata e di solito non serve per la normale circolazione dei veicoli.",
    },
    # --- Precedenze e incroci ---
    {
        "argomento": "Precedenze e incroci",
        "domanda": "In prossimità di un'intersezione il conducente deve sempre moderare la velocità, anche se ha diritto di precedenza.",
        "risposta": True,
        "semplice": "Vicino a un incrocio chi guida deve sempre rallentare, anche se tocca a lui passare per primo?",
        "spiegazione": "Sì. Anche se hai la precedenza, vicino a un incrocio devi rallentare per prudenza.",
    },
    {
        "argomento": "Precedenze e incroci",
        "domanda": "Negli incroci senza segnaletica bisogna dare la precedenza ai veicoli che provengono da sinistra.",
        "risposta": True,
        "semplice": "Negli incroci senza cartelli devi far passare prima chi arriva da sinistra?",
        "spiegazione": "No (falso nella regola generale: la frase dice sinistra!). La regola generale in Italia è dare la precedenza a chi arriva da DESTRA, salvo diversa segnalazione.",
    },
    {
        "argomento": "Precedenze e incroci",
        "domanda": "Chi si immette nel flusso della circolazione deve dare la precedenza ai veicoli già in marcia.",
        "risposta": True,
        "semplice": "Chi entra nella strada deve far passare prima i veicoli che stanno già passando?",
        "spiegazione": "Sì. Chi entra da un parcheggio, da una strada laterale o da un passo carrabile deve sempre dare la precedenza a chi già circola.",
    },
    {
        "argomento": "Precedenze e incroci",
        "domanda": "I veicoli che circolano su rotaie (tram, treni) hanno la precedenza, salvo diversa segnalazione.",
        "risposta": True,
        "semplice": "Tram e treni passano per primi, a meno che un segnale dica il contrario?",
        "spiegazione": "Sì. I veicoli su rotaie hanno sempre la precedenza rispetto agli altri veicoli, salvo diversa segnalazione.",
    },
    # --- Sosta, fermata e arresto ---
    {
        "argomento": "Sosta, fermata e arresto",
        "domanda": "La fermata permette al conducente di allontanarsi dal veicolo.",
        "risposta": False,
        "semplice": "Durante la fermata chi guida può andare via lasciando il veicolo?",
        "spiegazione": "No. Durante la fermata il conducente deve restare presente e pronto a ripartire subito.",
    },
    {
        "argomento": "Sosta, fermata e arresto",
        "domanda": "La sosta è la sospensione della marcia del veicolo protratta nel tempo, con possibilità di allontanarsi.",
        "risposta": True,
        "semplice": "La sosta significa lasciare il veicolo fermo per un po' di tempo potendo anche andare via?",
        "spiegazione": "Sì. La sosta dura nel tempo e chi guida può allontanarsi dal veicolo.",
    },
    {
        "argomento": "Sosta, fermata e arresto",
        "domanda": "L'arresto è l'interruzione della marcia del veicolo dovuta ad esigenze della circolazione.",
        "risposta": True,
        "semplice": "L'arresto significa fermare il veicolo perché lo impone il traffico o un segnale (come il semaforo rosso)?",
        "spiegazione": "Sì. L'arresto non è una scelta di parcheggio, ma un obbligo dovuto al traffico, allo stop o al semaforo.",
    },
    {
        "argomento": "Sosta, fermata e arresto",
        "domanda": "La sosta e la fermata sono vietate in corrispondenza dei passaggi a livello e sui binari.",
        "risposta": True,
        "semplice": "È vietato fermarsi o parcheggiare sui binari del treno o ai passaggi a livello?",
        "spiegazione": "Sì. Sui binari e nei passaggi a livello sono sempre vietate sia la sosta sia la fermata.",
    },
    # --- Sorpasso e velocità ---
    {
        "argomento": "Sorpasso e velocità",
        "domanda": "È consentito il sorpasso in prossimità di un dosso non visibile a doppio senso di circolazione.",
        "risposta": False,
        "semplice": "Puoi superare un'auto vicino a una salita/dosso dove non vedi chi arriva in senso contrario?",
        "spiegazione": "No. Su un dosso cieco a doppio senso non vedi chi viene di fronte: il sorpasso è vietato.",
    },
    {
        "argomento": "Sorpasso e velocità",
        "domanda": "Il conducente che viene sorpassato deve agevolare la manovra e non accelerare.",
        "risposta": True,
        "semplice": "Quando un'altra auto ti sta superando, devi facilitare il sorpasso e non aumentare la velocità?",
        "spiegazione": "Sì. Chi viene sorpassato deve tenersi vicino al margine destro e non deve accelerare.",
    },
    {
        "argomento": "Sorpasso e velocità",
        "domanda": "Il limite massimo di velocità nei centri abitati è di 50 km/h, salvo diversa segnalazione.",
        "risposta": True,
        "semplice": "In città il limite massimo è 50 km/h, se non ci sono cartelli diversi?",
        "spiegazione": "Sì. Nei centri abitati il limite generale è 50 km/h (può arrivare a 70 km/h solo se c'è un cartello apposito).",
    },
    {
        "argomento": "Sorpasso e velocità",
        "domanda": "La distanza di sicurezza deve essere sempre mantenuta per evitare tamponamenti.",
        "risposta": True,
        "semplice": "Devi sempre lasciare abbastanza spazio dal veicolo davanti per non tamponarlo se frena?",
        "spiegazione": "Sì. La distanza di sicurezza serve a fermarsi in tempo senza urtare il veicolo che precede.",
    },
    # --- Segnaletica e regole generali ---
    {
        "argomento": "Segnaletica e regole generali",
        "domanda": "Il conducente deve fermarsi, salvo diversa segnalazione, quando il semaforo proietta luce rossa.",
        "risposta": True,
        "semplice": "Chi guida deve fermarsi con il semaforo rosso, a meno che un vigile o un altro segnale dica diversamente?",
        "spiegazione": "Sì. Con la luce rossa accesa bisogna fermarsi prima della linea di arresto, salvo diverso ordine di un agente.",
    },
    {
        "argomento": "Segnaletica e regole generali",
        "domanda": "Gli ordini degli agenti del traffico prevalgono sulle prescrizioni date dai segnali stradali e dai semafori.",
        "risposta": True,
        "semplice": "Gli ordini del vigile valgono più dei cartelli e dei semafori?",
        "spiegazione": "Sì. Nella scala delle precedenze stradali, gli ordini degli agenti vengono prima di semafori e cartelli.",
    },
    {
        "argomento": "Segnaletica e regole generali",
        "domanda": "La parola 'eccetto' su un pannello integrativo indica che la regola vale esclusivamente per i veicoli raffigurati.",
        "risposta": False,
        "semplice": "La parola 'eccetto' vuol dire che la regola vale SOLO per i veicoli disegnati?",
        "spiegazione": "No. 'Eccetto' significa 'tranne': la regola vale per tutti, TRANNE che per i veicoli indicati.",
    },
    {
        "argomento": "Segnaletica e regole generali",
        "domanda": "In caso di traffico intenso è consentito circolare contromano per superare una coda.",
        "risposta": False,
        "semplice": "Se c'è traffico puoi andare nella direzione opposta vietata (contromano) per superare la fila?",
        "spiegazione": "No. Circolare contromano è sempre vietato e molto pericoloso.",
    },
]

# Correzione della domanda n.6 (indice 5) affinché la risposta booleana sia coerente con "sinistra" -> False
DOMANDE_BASE[5]["risposta"] = False
DOMANDE_BASE[5]["spiegazione"] = (
    "No. Negli incroci senza segnali bisogna dare la precedenza a chi arriva da DESTRA, non da sinistra."
)


def carica_archivio_domande():
    """Carica le domande da domande.json se presente nel repo, altrimenti usa DOMANDE_BASE."""
    percorso_json = os.path.join(os.path.dirname(__file__), "domande.json")
    if os.path.exists(percorso_json):
        try:
            with open(percorso_json, "r", encoding="utf-8") as f:
                dati = json.load(f)
            if isinstance(dati, list) and len(dati) > 0:
                return dati
        except Exception:
            pass
    return [dict(d) for d in DOMANDE_BASE]


# ============================================================
# prompt e collegamento AI (opzionale)
# ============================================================

def crea_prompt(testo, livello):
    return f"""
Sei un insegnante esperto del codice della strada italiano.
Devi aiutare una persona che studia per la patente B (livello linguistico {livello}).

Riscrivi il testo in italiano molto semplice ({livello}), senza cambiare il significato legale.
Fai molta attenzione a negazioni ed eccezioni (non, mai, sempre, solo, eccetto, salvo).

Testo originale:
{testo}

Rispondi esclusivamente con un oggetto json valido:
{{
    "italiano_semplice": "testo riscritto in italiano semplice",
    "parole_trappola": [
        {{"parola": "parola difficile", "spiegazione": "significato facile"}}
    ],
    "attenzione_a": "spiega negazioni, eccezioni o trabocchetti.",
    "esempio_pratico": "un esempio concreto e facile da capire."
}}
"""


def semplifica_con_ai(testo, provider, api_key, livello):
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
                    temperature=0.2,
                ),
            )
            contenuto = risposta.text
        elif provider == "ChatGPT":
            from openai import OpenAI

            client = OpenAI(api_key=api_key)
            risposta = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": "Sei un insegnante di italiano semplice e codice della strada."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
            )
            contenuto = risposta.choices[0].message.content
        else:
            return None, "Servizio AI non riconosciuto."

        risultato = json.loads(contenuto)
        return risultato, None
    except Exception as errore:
        return None, f"Errore durante la richiesta AI: {errore}"


# ============================================================
# stato della sessione
# ============================================================

if "archivio_domande" not in st.session_state:
    st.session_state.archivio_domande = carica_archivio_domande()

if "argomento_attivo" not in st.session_state:
    st.session_state.argomento_attivo = "Tutti gli argomenti"

if "lista_sessione" not in st.session_state:
    st.session_state.lista_sessione = [dict(d) for d in st.session_state.archivio_domande]

if "indice_quiz" not in st.session_state:
    st.session_state.indice_quiz = 0

if "risposte_quiz" not in st.session_state:
    st.session_state.risposte_quiz = {}

if "errori_salvati" not in st.session_state:
    st.session_state.errori_salvati = []


def aggiorna_lista_quiz(argomento, mescola=False):
    if argomento == "Tutti gli argomenti":
        filtrate = [dict(d) for d in st.session_state.archivio_domande]
    else:
        filtrate = [
            dict(d)
            for d in st.session_state.archivio_domande
            if d.get("argomento") == argomento
        ]
    if mescola:
        random.shuffle(filtrate)
    st.session_state.lista_sessione = filtrate
    st.session_state.indice_quiz = 0
    st.session_state.risposte_quiz = {}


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

mostra_sempre_semplice = st.sidebar.checkbox(
    "Mostra sempre la traduzione in italiano facile",
    value=True,
)

provider = st.sidebar.selectbox(
    "Servizio AI (opzionale)",
    ["Nessuno - solo modalità locale", "Gemini", "ChatGPT"],
)

api_key = ""
if provider == "Gemini":
    api_key = st.sidebar.text_input("Chiave API Gemini", type="password")
elif provider == "ChatGPT":
    api_key = st.sidebar.text_input("Chiave API OpenAI", type="password")

st.sidebar.divider()
st.sidebar.metric("Domande in archivio", len(st.session_state.archivio_domande))
st.sidebar.metric("Errori da ripassare", len(st.session_state.errori_salvati))


# ============================================================
# funzione glossario
# ============================================================

def mostra_glossario(termini):
    if not termini:
        st.info("Nessun termine tecnico rilevato nel glossario.")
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

tab_quiz, tab_errori, tab_simplify, tab_glossario = st.tabs(
    [
        "📝 quiz per argomento",
        f"❌ errori ({len(st.session_state.errori_salvati)})",
        "🔄 semplifica frase",
        "📚 glossario",
    ]
)


# ============================================================
# tab 1 - quiz per argomento e random
# ============================================================

with tab_quiz:
    argomenti_disponibili = ["Tutti gli argomenti"] + sorted(
        list({d.get("argomento", "Generale") for d in st.session_state.archivio_domande})
    )

    col_arg, col_rand = st.columns([3, 2])
    with col_arg:
        nuovo_argomento = st.selectbox(
            "Scegli argomento:",
            argomenti_disponibili,
            index=argomenti_disponibili.index(st.session_state.argomento_attivo)
            if st.session_state.argomento_attivo in argomenti_disponibili
            else 0,
        )
    with col_rand:
        st.write("")
        st.write("")
        if st.button("🔀 Mescola (Random)", use_container_width=True):
            st.session_state.argomento_attivo = nuovo_argomento
            aggiorna_lista_quiz(nuovo_argomento, mescola=True)
            st.rerun()

    if nuovo_argomento != st.session_state.argomento_attivo:
        st.session_state.argomento_attivo = nuovo_argomento
        aggiorna_lista_quiz(nuovo_argomento, mescola=False)
        st.rerun()

    domande = st.session_state.lista_sessione
    if not domande:
        st.warning("Nessuna domanda disponibile per questo argomento.")
    else:
        indice = min(st.session_state.indice_quiz, len(domande) - 1)
        domanda_corrente = domande[indice]

        st.progress((indice + 1) / len(domande))
        st.caption(
            f"Argomento: **{domanda_corrente.get('argomento', 'Generale')}** • "
            f"Domanda {indice + 1} di {len(domande)}"
        )

        st.subheader(domanda_corrente["domanda"])

        if mostra_sempre_semplice:
            testo_facile = domanda_corrente.get("semplice") or semplifica_frase_locale(
                domanda_corrente["domanda"]
            )
            st.info(f"💡 **In parole semplici:** {testo_facile}")

        risposta = st.radio(
            "La risposta è:",
            ["Vero", "Falso"],
            key=f"risposta_{st.session_state.argomento_attivo}_{indice}",
            horizontal=True,
        )

        if st.button("Controlla risposta", type="primary", key=f"chk_{indice}"):
            risposta_utente = risposta == "Vero"
            corretta = risposta_utente == domanda_corrente["risposta"]
            st.session_state.risposte_quiz[indice] = corretta

            if corretta:
                st.success("✅ Risposta corretta!")
            else:
                st.error(
                    f"❌ Risposta sbagliata. Quella giusta è: "
                    f"**{'VERO' if domanda_corrente['risposta'] else 'FALSO'}**."
                )
                # Salva negli errori se non è già presente
                if not any(
                    e["domanda"] == domanda_corrente["domanda"]
                    for e in st.session_state.errori_salvati
                ):
                    st.session_state.errori_salvati.append(dict(domanda_corrente))

            st.write(f"**Spiegazione:** {domanda_corrente['spiegazione']}")

            termini = trova_termini_nel_testo(domanda_corrente["domanda"])
            if termini:
                mostra_glossario(termini)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("⬅️ Precedente", disabled=(indice == 0), use_container_width=True):
                st.session_state.indice_quiz -= 1
                st.rerun()
        with col2:
            if st.button(
                "Successiva ➡️",
                disabled=(indice >= len(domande) - 1),
                use_container_width=True,
            ):
                st.session_state.indice_quiz += 1
                st.rerun()

        if len(st.session_state.risposte_quiz) == len(domande):
            corrette = sum(st.session_state.risposte_quiz.values())
            st.divider()
            st.metric("Punteggio scheda", f"{corrette}/{len(domande)}")


# ============================================================
# tab 2 - sezione dedicata agli errori
# ============================================================

with tab_errori:
    st.header("Ripassa i tuoi errori")
    errori = st.session_state.errori_salvati

    if not errori:
        st.success("Non hai ancora errori salvati! Quando sbagli una domanda nel quiz, apparirà qui.")
    else:
        st.write(f"Hai **{len(errori)}** domande sbagliate da ripassare.")
        if st.button("🗑️ Svuota lista errori"):
            st.session_state.errori_salvati = []
            st.rerun()

        st.divider()
        for idx_err, err in enumerate(list(errori)):
            with st.expander(f"❓ {err['domanda']}", expanded=(idx_err == 0)):
                st.caption(f"Argomento: {err.get('argomento', 'Generale')}")
                testo_facile = err.get("semplice") or semplifica_frase_locale(err["domanda"])
                st.info(f"💡 **In parole semplici:** {testo_facile}")

                scelta_err = st.radio(
                    "Riprova a rispondere:",
                    ["Vero", "Falso"],
                    key=f"err_radio_{idx_err}",
                    horizontal=True,
                )
                col_v_err, col_del_err = st.columns(2)
                with col_v_err:
                    if st.button("Verifica", key=f"err_chk_{idx_err}"):
                        if (scelta_err == "Vero") == err["risposta"]:
                            st.success("✅ Ora è corretta!")
                            st.write(err["spiegazione"])
                        else:
                            st.error("❌ Ancora sbagliata.")
                            st.write(err["spiegazione"])
                with col_del_err:
                    if st.button("✅ Ho capito, rimuovi", key=f"err_rm_{idx_err}"):
                        st.session_state.errori_salvati.pop(idx_err)
                        st.rerun()


# ============================================================
# tab 3 - semplifica una frase
# ============================================================

with tab_simplify:
    st.header("Semplifica una frase")
    st.write(
        "Incolla qui qualsiasi domanda dei quiz ministeriali. "
        "Funziona subito in modalità locale oppure con AI se inserisci una chiave."
    )

    testo_utente = st.text_area(
        "Inserisci qui la domanda originale:",
        height=140,
        placeholder="Esempio: In prossimità di un'intersezione il conducente deve moderare la velocità?",
    )

    if st.button("Semplifica il testo", type="primary"):
        if not testo_utente.strip():
            st.warning("Prima inserisci una frase.")
        elif provider == "Nessuno - solo modalità locale" or not api_key:
            st.subheader("Versione semplificata (locale)")
            st.success(semplifica_frase_locale(testo_utente))
            termini = trova_termini_nel_testo(testo_utente)
            mostra_glossario(termini)
        else:
            with st.spinner(f"Sto riscrivendo il testo al livello {livello_ai}..."):
                risultato_ai, errore = semplifica_con_ai(
                    testo_utente, provider, api_key, livello_ai
                )
            if errore:
                st.error(errore)
            else:
                st.subheader("Versione in italiano semplice")
                st.success(risultato_ai["italiano_semplice"])
                for parola in risultato_ai.get("parole_trappola", []):
                    st.write(f"• **{parola.get('parola', '')}**: {parola.get('spiegazione', '')}")
                st.write(f"**Attenzione a:** {risultato_ai.get('attenzione_a', '')}")
                st.write(f"**Esempio pratico:** {risultato_ai.get('esempio_pratico', '')}")


# ============================================================
# tab 4 - glossario
# ============================================================

with tab_glossario:
    st.header("Glossario del codice della strada")
    ricerca = st.text_input("Cerca una parola:", placeholder="Esempio: precedenza, corsia, dosso")
    termini_disponibili = list(GLOSSARIO_A1_A2.keys())
    if ricerca.strip():
        termini_disponibili = [
            t for t in termini_disponibili if ricerca.lower() in t.lower()
        ]
    mostra_glossario(termini_disponibili)

.....................

[
  {
    "argomento": "Strada e veicoli",
    "domanda": "La carreggiata comprende i marciapiedi e le piste ciclabili.",
    "risposta": false,
    "semplice": "La parte dove passano le auto (carreggiata) include anche marciapiedi e piste ciclabili?",
    "spiegazione": "No. La carreggiata è solo la parte della strada dove passano i veicoli. Marciapiedi e piste ciclabili fanno parte della 'strada', ma non della carreggiata."
  },
  {
    "argomento": "Strada e veicoli",
    "domanda": "La corsia può essere destinata alla normale marcia dei veicoli oppure al sorpasso.",
    "risposta": true,
    "semplice": "Una corsia può servire per guidare normalmente oppure per sorpassare?",
    "spiegazione": "Sì. Una carreggiata può avere più corsie: alcune per la marcia normale, altre per il sorpasso o per svoltare."
  },
  {
    "argomento": "Strada e veicoli",
    "domanda": "I ciclomotori sono considerati autoveicoli.",
    "risposta": false,
    "semplice": "I motorini (ciclomotori) sono considerati come le auto (autoveicoli)?",
    "spiegazione": "No. Gli autoveicoli hanno almeno quattro ruote; i ciclomotori hanno due o tre ruote e motore piccolo (fino a 50 cc)."
  },
  {
    "argomento": "Strada e veicoli",
    "domanda": "La banchina è una parte della strada posta al di fuori della carreggiata.",
    "risposta": true,
    "semplice": "La banchina si trova fuori dalla parte dove passano normalmente le auto?",
    "spiegazione": "Sì. La banchina sta accanto al bordo della carreggiata e di solito non serve per la normale circolazione dei veicoli."
  },
  {
    "argomento": "Strada e veicoli",
    "domanda": "L'isola di traffico serve a facilitare l'incanalamento dei veicoli verso varie direzioni.",
    "risposta": true,
    "semplice": "La zona dipinta o rialzata sull'asfalto (isola di traffico) serve a guidare le auto nelle giuste direzioni?",
    "spiegazione": "Sì. L'isola di traffico divide le correnti di traffico e non può essere attraversata dai veicoli."
  },
  {
    "argomento": "Strada e veicoli",
    "domanda": "I quadricicli leggeri sono assimilati ai ciclomotori.",
    "risposta": true,
    "semplice": "Le minicar a 4 ruote leggere hanno le stesse regole dei motorini (ciclomotori)?",
    "spiegazione": "Sì. I quadricicli leggeri (velocità massima 45 km/h) seguono le stesse regole dei ciclomotori."
  },
  {
    "argomento": "Strada e veicoli",
    "domanda": "La pista ciclabile può essere percorsa dai motocicli se non vi sono biciclette.",
    "risposta": false,
    "semplice": "Le moto possono andare sulla pista ciclabile quando non ci sono biciclette?",
    "spiegazione": "No. La pista ciclabile è riservata esclusivamente alle biciclette."
  },
  {
    "argomento": "Strada e veicoli",
    "domanda": "Il salvagente è una parte della strada rialzata o protetta destinata al riparo o alla sosta dei pedoni.",
    "risposta": true,
    "semplice": "Il salvagente è una piccola pedana protetta dove i pedoni possono fermarsi al sicuro mentre attraversano o aspettano il tram?",
    "spiegazione": "Sì. Il salvagente protegge i pedoni che attraversano la strada o salgono/scendono dai mezzi pubblici."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "In prossimità di un'intersezione il conducente deve sempre moderare la velocità, anche se ha diritto di precedenza.",
    "risposta": true,
    "semplice": "Vicino a un incrocio chi guida deve sempre rallentare, anche se tocca a lui passare per primo?",
    "spiegazione": "Sì. Anche se hai la precedenza, vicino a un incrocio devi rallentare per prudenza."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "Negli incroci senza segnaletica bisogna dare la precedenza ai veicoli che provengono da sinistra.",
    "risposta": false,
    "semplice": "Negli incroci senza cartelli devi far passare prima chi arriva da sinistra?",
    "spiegazione": "No. Negli incroci senza segnali bisogna dare la precedenza a chi arriva da DESTRA, non da sinistra."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "Chi si immette nel flusso della circolazione deve dare la precedenza ai veicoli già in marcia.",
    "risposta": true,
    "semplice": "Chi entra nella strada deve far passare prima i veicoli che stanno già passando?",
    "spiegazione": "Sì. Chi entra da un parcheggio, da una strada laterale o da un passo carrabile deve sempre dare la precedenza a chi già circola."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "I veicoli che circolano su rotaie (tram, treni) hanno la precedenza, salvo diversa segnalazione.",
    "risposta": true,
    "semplice": "Tram e treni passano per primi, a meno che un segnale dica il contrario?",
    "spiegazione": "Sì. I veicoli su rotaie hanno sempre la precedenza rispetto agli altri veicoli, salvo diversa segnalazione."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "Uscendo da un passo carrabile bisogna dare la precedenza sia ai veicoli sia ai pedoni che transitano sulla strada.",
    "risposta": true,
    "semplice": "Quando esci con l'auto da un garage o cortile (passo carrabile), devi far passare prima auto e pedoni?",
    "spiegazione": "Sì. Chi esce da un passo carrabile o da un luogo non soggetto a pubblico passaggio deve dare la precedenza a tutti."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "In un incrocio regolato da semaforo a luce gialla lampeggiante si applica la regola generale della precedenza a destra, salvo diversa segnalazione.",
    "risposta": true,
    "semplice": "Se il semaforo lampeggia solo con la luce gialla, devi dare la precedenza a chi arriva da destra (se non ci sono altri cartelli)?",
    "spiegazione": "Sì. Il giallo lampeggiante indica di rallentare e fare attenzione; se mancano altri cartelli di precedenza, vale la regola di dare la precedenza a destra."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "Bisogna sempre dare la precedenza ai veicoli della polizia e alle ambulanze quando hanno in funzione sia la sirena sia il lampeggiante blu.",
    "risposta": true,
    "semplice": "Devi sempre lasciare strada libera a polizia e ambulanze quando usano insieme sirena e luce blu?",
    "spiegazione": "Sì. Quando sirena e lampeggiante blu sono attivi insieme, i mezzi di soccorso hanno la precedenza assoluta."
  },
  {
    "argomento": "Precedenze e incroci",
    "domanda": "Chi intende effettuare l'inversione di marcia deve dare la precedenza ai veicoli che provengono sia da destra sia da sinistra.",
    "risposta": true,
    "semplice": "Prima di fare inversione a U, devi far passare tutte le auto che arrivano in entrambi i sensi?",
    "spiegazione": "Sì. L'inversione di marcia è una manovra delicata e chi la compie deve dare la precedenza a tutti gli altri veicoli."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "La fermata permette al conducente di allontanarsi dal veicolo.",
    "risposta": false,
    "semplice": "Durante la fermata chi guida può andare via lasciando il veicolo?",
    "spiegazione": "No. Durante la fermata il conducente deve restare presente e pronto a ripartire subito."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "La sosta è la sospensione della marcia del veicolo protratta nel tempo, con possibilità di allontanarsi.",
    "risposta": true,
    "semplice": "La sosta significa lasciare il veicolo fermo per un po' di tempo potendo anche andare via?",
    "spiegazione": "Sì. La sosta dura nel tempo e chi guida può allontanarsi dal veicolo."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "L'arresto è l'interruzione della marcia del veicolo dovuta ad esigenze della circolazione.",
    "risposta": true,
    "semplice": "L'arresto significa fermare il veicolo perché lo impone il traffico o un segnale (come il semaforo rosso)?",
    "spiegazione": "Sì. L'arresto non è una scelta di parcheggio, ma un obbligo dovuto al traffico, allo stop o al semaforo."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "La sosta e la fermata sono vietate in corrispondenza dei passaggi a livello e sui binari.",
    "risposta": true,
    "semplice": "È vietato fermarsi o parcheggiare sui binari del treno o ai passaggi a livello?",
    "spiegazione": "Sì. Sui binari e nei passaggi a livello sono sempre vietate sia la sosta sia la fermata."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "Nei centri abitati è vietato sostare a meno di 5 metri dagli incroci, salvo diversa segnalazione.",
    "risposta": true,
    "semplice": "In città è vietato parcheggiare troppo vicino agli incroci (a meno di 5 metri), se non ci sono strisce che lo permettono?",
    "spiegazione": "Sì. Parcheggiare a meno di 5 metri da un'intersezione toglie visibilità agli altri conducenti ed è vietato."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "Davanti ai passi carrabili è vietata la sosta, ma è consentita la fermata purché il veicolo non rechi intralcio.",
    "risposta": true,
    "semplice": "Davanti a un passo carrabile non puoi parcheggiare, ma puoi fermarti per poco tempo senza bloccare il passaggio?",
    "spiegazione": "Sì. Davanti a un passo carrabile è vietata la sosta, mentre la breve fermata (con conducente pronto a spostarsi) è permessa."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "La sosta e la fermata sono vietate nelle gallerie, salvo diversa segnalazione.",
    "risposta": true,
    "semplice": "Dentro le gallerie è vietato parcheggiare o fermarsi, a meno che un cartello dica il contrario?",
    "spiegazione": "Sì. In galleria e nei sottovia è vietato sia sostare sia fermarsi, perché è molto pericoloso."
  },
  {
    "argomento": "Sosta, fermata e arresto",
    "domanda": "Sulle strisce pedonali (attraversamenti pedonali) è consentita la fermata purché non passino pedoni.",
    "risposta": false,
    "semplice": "Puoi fermarti sulle strisce pedonali se in quel momento non ci sono pedoni?",
    "spiegazione": "No. Sugli attraversamenti pedonali e sulle piste ciclabili sono sempre vietate sia la sosta sia la fermata."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "È consentito il sorpasso in prossimità di un dosso non visibile a doppio senso di circolazione.",
    "risposta": false,
    "semplice": "Puoi superare un'auto vicino a una salita/dosso dove non vedi chi arriva in senso contrario?",
    "spiegazione": "No. Su un dosso cieco a doppio senso non vedi chi viene di fronte: il sorpasso è vietato."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "Il conducente che viene sorpassato deve agevolare la manovra e non accelerare.",
    "risposta": true,
    "semplice": "Quando un'altra auto ti sta superando, devi facilitare il sorpasso e non aumentare la velocità?",
    "spiegazione": "Sì. Chi viene sorpassato deve tenersi vicino al margine destro e non deve accelerare."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "Il limite massimo di velocità nei centri abitati è di 50 km/h, salvo diversa segnalazione.",
    "risposta": true,
    "semplice": "In città il limite massimo è 50 km/h, se non ci sono cartelli diversi?",
    "spiegazione": "Sì. Nei centri abitati il limite generale è 50 km/h (può arrivare a 70 km/h solo se c'è un cartello apposito)."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "La distanza di sicurezza deve essere sempre mantenuta per evitare tamponamenti.",
    "risposta": true,
    "semplice": "Devi sempre lasciare abbastanza spazio dal veicolo davanti per non tamponarlo se frena?",
    "spiegazione": "Sì. La distanza di sicurezza serve a fermarsi in tempo senza urtare il veicolo che precede."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "Il sorpasso a destra è consentito quando il conducente del veicolo da sorpassare ha segnalato che intende svoltare a sinistra.",
    "risposta": true,
    "semplice": "Puoi sorpassare a destra se l'auto davanti ha messo la freccia a sinistra per svoltare (e c'è spazio)?",
    "spiegazione": "Sì. Quando il veicolo davanti ha già segnalato la svolta a sinistra e si è spostato verso il centro, è permesso sorpassarlo a destra."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "È vietato sorpassare un veicolo che si è fermato per consentire ai pedoni di attraversare la carreggiata.",
    "risposta": true,
    "semplice": "Se un'auto si ferma alle strisce per far passare un pedone, è vietato sorpassarla?",
    "spiegazione": "Sì. È vietato sorpassare veicoli fermi agli attraversamenti pedonali o ai semafori, perché potresti investire i pedoni nascosti."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "Sulle autostrade il limite massimo generale di velocità per le autovetture è di 130 km/h, salvo diversa segnalazione.",
    "risposta": true,
    "semplice": "In autostrada il limite massimo normale per le auto è 130 km/h, se non ci sono cartelli o pioggia?",
    "spiegazione": "Sì. In autostrada il limite generale è 130 km/h (scende a 110 km/h in caso di pioggia o neve, e a 100 km/h per i neopatentati)."
  },
  {
    "argomento": "Sorpasso e velocità",
    "domanda": "La distanza di sicurezza aumenta all'aumentare della velocità del veicolo.",
    "risposta": true,
    "semplice": "Più vai veloce, più spazio devi lasciare dall'auto davanti a te?",
    "spiegazione": "Sì. A velocità più alta serve più spazio per reagire e frenare, quindi la distanza di sicurezza deve essere maggiore."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "Il conducente deve fermarsi, salvo diversa segnalazione, quando il semaforo proietta luce rossa.",
    "risposta": true,
    "semplice": "Chi guida deve fermarsi con il semaforo rosso, a meno che un vigile o un altro segnale dica diversamente?",
    "spiegazione": "Sì. Con la luce rossa accesa bisogna fermarsi prima della linea di arresto, salvo diverso ordine di un agente."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "Gli ordini degli agenti del traffico prevalgono sulle prescrizioni date dai segnali stradali e dai semafori.",
    "risposta": true,
    "semplice": "Gli ordini del vigile valgono più dei cartelli e dei semafori?",
    "spiegazione": "Sì. Nella scala delle precedenze stradali, gli ordini degli agenti vengono prima di semafori e cartelli."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "La parola 'eccetto' su un pannello integrativo indica che la regola vale esclusivamente per i veicoli raffigurati.",
    "risposta": false,
    "semplice": "La parola 'eccetto' vuol dire che la regola vale SOLO per i veicoli disegnati?",
    "spiegazione": "No. 'Eccetto' significa 'tranne': la regola vale per tutti, TRANNE che per i veicoli indicati."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "In caso di traffico intenso è consentito circolare contromano per superare una coda.",
    "risposta": false,
    "semplice": "Se c'è traffico puoi andare nella direzione opposta vietata (contromano) per superare la fila?",
    "spiegazione": "No. Circolare contromano è sempre vietato e molto pericoloso."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "I segnali di pericolo hanno di norma forma triangolare con il vertice rivolto verso l'alto.",
    "risposta": true,
    "semplice": "I cartelli che avvisano di un pericolo sono di solito a forma di triangolo con la punta in alto?",
    "spiegazione": "Sì. Quasi tutti i segnali di pericolo sono triangolari con la punta verso l'alto e bordo rosso."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "La striscia longitudinale continua al centro della carreggiata può essere oltrepassata per effettuare un sorpasso.",
    "risposta": false,
    "semplice": "Puoi superare la linea bianca continua al centro della strada per fare un sorpasso?",
    "spiegazione": "No. La striscia continua non deve mai essere oltrepassata con le ruote."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "Quando si accende la luce gialla fissa del semaforo bisogna fermarsi prima della linea di arresto, a meno che non si sia così vicini da non potersi arrestare in sicurezza.",
    "risposta": true,
    "semplice": "Con il semaforo giallo fisso devi fermarti prima della striscia, tranne se sei ormai troppo vicino e frenare sarebbe pericoloso?",
    "spiegazione": "Sì. Con il giallo fisso bisogna fermarsi se si può farlo in sicurezza; se si è già troppo vicini all'incrocio, bisogna liberarlo subito."
  },
  {
    "argomento": "Segnaletica e regole generali",
    "domanda": "I segnali temporanei (usati nei cantieri stradali) hanno fondo di colore giallo e prevalgono sui segnali permanenti.",
    "risposta": true,
    "semplice": "I cartelli gialli dei lavori in corso valgono più dei cartelli normali fissi?",
    "spiegazione": "Sì. La segnaletica temporanea ha sfondo giallo e sostituisce temporaneamente quella permanente."
  }
]

st.divider()
st.caption(
    "⚠️ Strumento di supporto allo studio. Non sostituisce il manuale ufficiale o le lezioni di scuola guida."
)
