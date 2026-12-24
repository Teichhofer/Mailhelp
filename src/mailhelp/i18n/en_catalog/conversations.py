"""10.3 conversations: sent messages, the conversation in the analysis and contradictions."""

CATALOG = {
    "Bis zum Widerruf, höchstens {count} Nachrichten der letzten 365 Tage":
        "Until revoked, at most {count} messages of the last 365 days",
    "Der Server nennt als Gesendet-Ordner: {folders}": "The server names as sent folder: {folders}",
    "Eigene Antwort": "Own reply",
    "Ein Widerruf sperrt die Nachrichten sofort und löscht sie beim nächsten Abruf.":
        "A revocation blocks the messages at once and deletes them at the next fetch.",
    "Freigegeben; wird beim nächsten Abruf gelesen.": "Released; read at the next fetch.",
    "Freigegeben; {count} eigene Nachrichten gelesen.": "Released; {count} own messages read.",
    "Gesendet-Ordner": "Sent folder",
    "Gesendet-Ordner · Kopfzeilen, Empfänger, Betreff und eigener Text":
        "Sent folder · headers, recipients, subject and own text",
    "Gesendete Nachrichten": "Sent messages",
    "Gesendete Nachrichten für Verlauf und Analyse freigeben": "Release sent messages for conversation and analysis",
    "Gesendete Nachrichten im Verlauf": "Sent messages in the conversation",
    "Gesendete Nachrichten · {label}": "Sent messages · {label}",
    "Mit der Freigabe liest Mailhelp den gewählten Gesendet-Ordner nur lesend mit und zeigt deine Antworten im "
    "Mailverlauf. Gespeichert werden Kopfzeilen, Empfänger, Betreff und dein eigener Text ohne Zitate, höchstens "
    "{count} Nachrichten der letzten 365 Tage. Entwürfe und Nachrichten fremder Absender bleiben außen vor; nichts "
    "wird gesendet oder markiert.":
        "With the release Mailhelp reads the chosen sent folder read-only and shows your replies in the email "
        "conversation. Stored are headers, recipients, subject and your own text without quotes, at most {count} "
        "messages of the last 365 days. Drafts and messages of other senders stay out; nothing is sent or marked.",
    # 10.3.1 (AP 23)
    "Die Analyse bezieht sie als Verlauf ein und gibt sie dabei an den KI-Anbieter weiter.":
        "The analysis includes them as conversation and passes them to the AI provider for that.",
    "Die Analyse bezieht den Verlauf erst ein, wenn die Promptvorlagen ihn erklären; bis dahin erreicht keine "
    "gesendete Nachricht den KI-Anbieter.":
        "The analysis includes the conversation only once the prompt templates explain it; until then no sent "
        "message reaches the AI provider.",
    "Die Analyse dieser Mail bezog {count} frühere Beiträge des Verlaufs ein.":
        "The analysis of this email included {count} earlier contributions of the conversation.",
    "{count} ältere Beiträge lagen außerhalb der Grenze für den Modellkontext und blieben außen vor.":
        "{count} older contributions lay beyond the limit for the model context and were left out.",
    "Bei der Analyse fehlten {count} Nachrichten, auf die sich der Verlauf bezieht.":
        "During the analysis, {count} messages the conversation refers to were missing.",
    "Lücke: {count} Nachrichten, auf die sich dieser Verlauf bezieht, liegen nicht vor.":
        "Gap: {count} messages this conversation refers to are not available.",
    "Eigene Nachricht vom {when}": "Own message of {when}",
    "Nachricht einer anderen Person vom {when}": "Message of another person of {when}",
    "Beleg aus dem Verlauf:": "Evidence from the conversation:",
    # 10.3.2 (AP 27)
    "Korrigiert durch eine spätere Mail": "Corrected by a later email",
    "Nicht freigegeben; gesendete Nachrichten werden nicht gelesen.": "Not released; sent messages are not read.",
    # 10.3.3 (joint acceptance)
    "Beleg aus einer eigenen gesendeten Nachricht – ausgeblendet, weil sie nicht mehr freigegeben ist":
        "Evidence from one of your sent messages – hidden because it is no longer released",
}
