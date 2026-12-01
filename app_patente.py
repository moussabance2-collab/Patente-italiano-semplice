import json
import os
import re
import streamlit as st

st.set_page_config(
    page_title="Patente B - Italiano Semplice",
    page_icon="🚗",
    layout="centered",
)

# --- 1. DATABASE ESPANSO: GLOSSARIO E REGOLE ---
GLOSSARIO_TERMINI = {
    "in prossimità": {
        "significato_stradale": "Vicino a un luogo o punto preciso (non necessariamente sopra).",
        "sinonimi": ["vicino a", "nei pressi di"],
        "attenzione": "Non significa 'esattamente sopra' o 'a 500 metri di distanza'.",
        "uso_quotidiano": "In italiano normale è formale; nella vita di tutti i giorni si dice 'vicino a'.",
    },
    "sorpasso": {
        "significato_stradale": "Manovra in cui un veicolo supera un altro veicolo in movimento lungo la stessa corsia.",
        "sinonimi": ["superare un altro mezzo", "manovra di superamento"],
        "attenzione": "È diverso dal 'superamento', che avviene quando un veicolo resta nella propria corsia o il veicolo davanti è fermo.",
        "uso_quotidiano": "Si usa anche in senso figurato (es. sorpassare un rivale).",
    },
    "fermata": {
        "significato_stradale": "Temporanea sospensione della marcia per far salire o scendere persone o per brevi operazioni, con il conducente pronto a ripartire.",
        "sinonimi": ["arresto breve con conducente presente"],
        "attenzione": "Diversa dalla 'sosta' (fermarsi più a lungo o allontanarsi dal veicolo).",
        "uso_quotidiano": "Può indicare anche il luogo dove si ferma il bus ('la fermata dell'autobus').",
    },
    "sosta": {
        "significato_stradale": "Sospensione della marcia del veicolo protratta nel tempo, con possibilità di allontanarsi.",
        "sinonimi": ["lasciare il veicolo fermo", "parcheggiare"],
        "attenzione": "Non confonderla con 'fermata' o 'arresto' (arresto = fermarsi per semaforo, traffico o stop).",
        "uso_quotidiano": "Spesso usata come sinonimo generico di parcheggio, ma nel Codice della Strada ha regole precise.",
    },
    "arresto": {
        "significato_stradale": "Interruzione della marcia dovuta a esigenze della circolazione (es. semaforo rosso, coda, vigile, stop).",
        "sinonimi": ["fermarsi per il traffico o un segnale"],
        "attenzione": "Non è una scelta del guidatore come la 'fermata' o la 'sosta', ma un obbligo imposto dalla strada.",
        "uso_quotidiano": "Nel linguaggio comune significa 'cattura da parte della polizia' o 'blocco improvviso'.",
    },
    "carreggiata": {
        "significato_stradale": "Parte della strada destinata normalmente allo scorrimento dei veicoli (può avere una o più corsie).",
        "sinonimi": ["parte della strada dove passano le auto"],
        "attenzione": "Diversa da 'corsia' (una singola striscia dentro la carreggiata) e da 'marciapiede'.",
        "uso_quotidiano": "Termine quasi esclusivamente tecnico/stradale.",
    },
    "intersezione": {
        "significato_stradale": "Incrocio a raso (allo stesso livello) o a livelli sfalsati (con ponti/rampe) tra due o più strade.",
        "sinonimi": ["incrocio"],
        "attenzione": "Nei quiz si usa quasi sempre 'intersezione' invece della parola comune 'incrocio'.",
        "uso_quotidiano": "In matematica o geometria indica il punto in cui due linee si incontrano.",
    },
    "dare la precedenza": {
        "significato_stradale": "Lasciare passare prima gli altri veicoli (o pedoni) senza costringerli a frenare brusco o cambiare direzione.",
        "sinonimi": ["far passare prima gli altri"],
        "attenzione": "Non significa per forza fermarsi a zero (quello è lo STOP), ma rallentare e lasciare strada libera.",
        "uso_quotidiano": "Si usa anche parlando (es. dare la precedenza a chi parla).",
    },
    "salvo diversa segnalazione": {
        "significato_stradale": "La regola vale a meno che un cartello, un semaforo o un vigile dica il contrario.",
        "sinonimi": ["se non ci sono cartelli diversi", "a meno che un segnale non indichi altro"],
        "attenzione": "Attenzione alle parole 'salvo' o 'eccetto': introducono un'eccezione alla regola.",
        "uso_quotidiano": "Espressione formale/burocratica.",
    },
    "conducente": {
        "significato_stradale": "La persona che guida il veicolo (non il passeggero).",
        "sinonimi": ["chi guida", "guidatore"],
        "attenzione": "Non significa 'chi possiede l'auto' (proprietario).",
        "uso_quotidiano": "Usato soprattutto in ambito trasporti, assicurazioni e leggi.",
    },
}

# Ordine corretto: frasi più lunghe/negative prima delle forme positive
SOSTITUZIONI_SEMPLICI = [
    (r"\bnon è consentito\b", "non è permesso (è vietato)"),
    (r"\bè consentito\b", "è permesso (puoi)"),
    (r"\bsalvo diversa segnalazione\b", "se un cartello non dice il contrario"),
    (r"\bin prossimità di\b", "vicino a"),
    (r"\bin prossimità\b", "vicino"),
    (r"\bprotratta nel tempo\b", "che dura di più"),
    (r"\bsospensione della marcia\b", "fermarsi con il veicolo"),
    (r"\binterruzione della marcia\b", "fermarsi per il traffico o un segnale"),
    (r"\bintersezione\b", "incrocio"),
    (r"\bil conducente\b", "chi guida"),
    (r"\bveicolo a motore\b", "mezzo con un motore (auto, moto, camion...)"),
    (r"\bproietta luce rossa\b", "ha la luce rossa accesa"),
    (r"\bmoderare la velocità\b", "rallentare"),
]

DOMANDE_ESEMPIO = [
    {
        "id": 1,
        "originale": "È consentito il sorpasso in prossimità di un dosso non visibile a doppio senso di circolazione?",
        "risposta": False,
        "parole_chiave": ["sorpasso", "in prossimità", "salvo diversa segnalazione"],
        "spiegazione_chiave": "Su un dosso cieco a doppio senso non vedi chi arriva di fronte: la frase chiede se 'È consentito', quindi è FALSA (è vietato).",
        "semplificata_manuale": "Puoi superare un'auto vicino a una salita/dosso dove non vedi chi arriva in senso contrario? NO (è vietato).",
    },
    {
        "id": 2,
        "originale": "La sosta è la sospensione della marcia del veicolo protratta nel tempo, con possibilità di allontanarsi.",
        "risposta": True,
        "parole_chiave": ["sosta", "fermata", "conducente"],
        "spiegazione_chiave": "Qui viene definita correttamente la 'sosta': fermarsi più a lungo, potendo anche andare via dal veicolo.",
        "semplificata_manuale": "La sosta significa lasciare il veicolo fermo per un po' di tempo, potendo anche allontanarti. È VERO.",
    },
    {
        "id": 3,
        "originale": "Il conducente deve fermarsi, salvo diversa segnalazione, quando il semaforo proietta luce rossa.",
        "risposta": True,
        "parole_chiave": ["conducente", "salvo diversa segnalazione"],
        "spiegazione_chiave": "Chi guida deve fermarsi col rosso, a meno che ad esempio un vigile/agente del traffico dia indicazioni diverse.",
        "semplificata_manuale": "Chi guida deve fermarsi con il semaforo rosso, a meno che ci sia un ordine diverso. È VERO.",
    },
    {
        "id": 4,
        "originale": "L'arresto è l'interruzione della marcia del veicolo dovuta ad esigenze della circolazione.",
        "risposta": True,
        "parole_chiave": ["arresto", "fermata", "sosta"],
        "spiegazione_chiave": "Esatto: l'arresto non dipende dalla volontà di parcheggiare, ma dal traffico, da uno stop o dal semaforo rosso.",
        "semplificata_manuale": "L'arresto significa fermare il veicolo perché lo impone il traffico o un segnale (come il rosso). È VERO.",
    },
    {
        "id": 5,
        "originale": "In prossimità di una intersezione, il conducente deve sempre moderare la velocità, anche se ha diritto di precedenza.",
        "risposta": True,
        "parole_chiave": ["in prossimità", "intersezione", "dare la precedenza", "conducente"],
        "spiegazione_chiave": "Anche se hai la precedenza, vicino a un incrocio devi comunque rallentare per prudenza.",
        "semplificata_manuale": "Vicino a un incrocio, chi guida deve sempre rallentare, anche se tocca a lui passare per primo. È VERO.",
    },
    {
        "id": 6,
        "originale": "La carreggiata comprende i marciapiedi e le piste ciclabili.",
        "risposta": False,
        "parole_chiave": ["carreggiata"],
        "spiegazione_chiave": "Falso: la carreggiata è solo la parte destinata ai veicoli. Marciapiedi e piste ciclabili fanno parte della 'strada', non della carreggiata.",
        "semplificata_manuale": "La parte di strada dove passano le auto (carreggiata) include anche i marciapiedi e le piste ciclabili? NO (è falso).",
    },
]


# --- 2. FUNZIONI DI SEMPLIFICAZIONE (LOCALE + AI) ---
def semplifica_frase_locale(testo: str) -> str:
    risultato = testo
    for pattern, rimpiazzo in SOSTITUZIONI_SEMPLICI:
        risultato = re.sub(pattern, rimpiazzo, risultato, flags=re.IGNORECASE)
    return risultato


def semplifica_con_ai(testo: str, api_key: str) -> dict:
    """Usa Google Gemini (se disponibile) per spiegare la domanda in italiano semplice."""
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        return {"errore": "Libreria `google-genai` non installata. Esegui: `pip install google-genai`"}

    prompt = f"""
    Sei un insegnante di scuola guida italiano esperto nell'aiutare studenti stranieri o con difficoltà linguistiche a capire i quiz della Patente B.
    Analizza questa affermazione dei quiz ministeriali:
    "{testo}"

    Rispondi ESCLUSIVAMENTE con un oggetto JSON valido con questa struttura:
    {{
        "italiano_semplice": "Riscrivi la frase in italiano quotidiano, chiaro e diretto (livello A2/B1), senza cambiare il senso legale.",
        "parole_trappola": ["lista di massimo 3 parole difficili o burocratiche presenti nella frase"],
        "attenzione_a": "Spiega in 1-2 frasi semplici qual è il concetto chiave o la trappola grammaticale (es. negazioni, eccezioni come 'salvo', 'sempre', 'mai').",

