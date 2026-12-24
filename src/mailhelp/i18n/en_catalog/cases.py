"""10.4 (Planung 10.4): cases and their members."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    # 10.4.0 (AP 19)
    "Vorgänge und Fristen": "Cases and deadlines",
    "Laufende Vorgänge": "Current cases",
    "Alle Vorgänge": "All cases",
    "Vorgang dieser Mail": "Case of this email",
    "Vorgang wählen": "Choose a case",
    "Neuer Vorgang": "New case",
    "Mails, Aufgaben, Termine und Vorschläge eines Anlasses mit offenen Punkten und Fristen.":
        "Emails, tasks, events and proposals of one occasion with open items and deadlines.",
    "Noch keine Vorgänge. Auf der Seite einer Mail lässt sich einer anlegen.":
        "No cases yet. You can start one on the page of an email.",
    "Mails desselben Gesprächs, die noch zu keinem Vorgang gehören.":
        "Emails of the same conversation that do not belong to a case yet.",
    "Diese Mail gehört noch zu keinem Vorgang. Ein Vorgang bündelt sie mit ihren Aufgaben und Terminen.":
        "This email does not belong to a case yet. A case bundles it with its tasks and events.",
    "Ein Vorgang bündelt nur. Bestätigen, Ändern und Erledigen geschieht beim jeweiligen Vorschlag, Termin oder "
    "unter Wiedervorlage. Zuordnung lösen, Trennen und Auflösen löschen keinen Termin, ändern keinen Vorschlag und "
    "verschicken keine Erinnerung.":
        "A case only bundles. Confirming, changing and finishing happen at the proposal, the event or under "
        "Follow-up. Removing, splitting and dissolving delete no event, change no proposal and send no reminder.",
    "Vorschläge zum Zusammenführen": "Suggestions to combine",
    "Als Vorgang übernehmen": "Make it a case",
    "Nicht vorschlagen": "Do not suggest",
    "{mails} Mails, {tasks} Aufgaben, {events} Termine": "{mails} emails, {tasks} tasks, {events} events",
    "nächste Frist: {when}": "next deadline: {when}",
    "keine offene Frist": "no open deadline",
    "1 offener Punkt": "1 open item",
    "{count} offene Punkte": "{count} open items",
    "{count} Elemente": "{count} items",
    "Nächste Frist": "Next deadline",
    "Nächster Termin": "Next event",
    "kein anstehender Termin": "no upcoming event",
    "nicht angegeben": "not given",
    "Offene Punkte": "Open items",
    "Nichts mehr offen.": "Nothing left open.",
    "Zugehörig": "Belongs to it",
    "{title} – {when}": "{title} – {when}",
    "Termin: {when}": "Event: {when}",
    "Frist: {when}": "Deadline: {when}",
    "Zuständig: {who}": "Responsible: {who}",
    "{count} offene Rückfrage": "{count} open question",
    "{count} offene Rückfragen": "{count} open questions",
    "{status} · erledigt": "{status} · done",
    "Rückmeldung offen": "Reply open",
    "Rückmeldung erledigt": "Reply done",
    "Zuordnung lösen": "Remove from case",
    "Vorgang ändern": "Change case",
    "Titel speichern": "Save title",
    "In einen neuen Vorgang verschieben": "Move to a new case",
    "Titel des neuen Vorgangs": "Title of the new case",
    "Trennen": "Split",
    "Mit Vorgang zusammenführen": "Combine with case",
    "Zusammenführen": "Combine",
    "Vorgang auflösen": "Dissolve case",
    "Neuen Vorgang anlegen": "Start a new case",
    "Zu Vorgang hinzufügen": "Add to case",
    "Gehört zum Vorgang": "Belongs to the case",
    "Vorgang: {title}": "Case: {title}",
    "{title} (getrennt)": "{title} (split)",
    "Die Vorgänge wurden inzwischen geändert, etwa auf einem anderen Gerät. Bitte die Angaben prüfen und erneut "
    "wählen.": "The cases were changed meanwhile, for example on another device. Please check and choose again.",
    "Dieser Vorschlag gilt nicht mehr.": "This suggestion no longer applies.",
    "Diesen Vorgang gibt es nicht (mehr).": "This case does not exist (any more).",
    "Bitte einen Titel angeben.": "Please enter a title.",
    "Dieses Element gehört nicht (mehr) zum Vorgang.": "This item does not belong to the case (any more).",
    "Diese Vorgänge lassen sich nicht zusammenführen.": "These cases cannot be combined.",
    "Bitte einige, aber nicht alle Elemente für den neuen Vorgang wählen.":
        "Please choose some, but not all items for the new case.",
    "Zu viele Vorgänge; bitte erledigte auflösen.": "Too many cases; please dissolve finished ones.",
    "Diese Mail gehört schon zu einem Vorgang.": "This email belongs to a case already.",
    "Diese Mail lässt sich diesem Vorgang nicht zuordnen.": "This email cannot be added to this case.",
    "Vorgänge mit Verweisen": "Cases with references",
    "Vorgänge · Titel und Verweise auf Mails, Aufgaben und Termine":
        "Cases · title and references to emails, tasks and events",
    "Abgelehnte Vorschläge": "Declined suggestions",
    "Vorgänge · nur Kennungen und Zeitpunkte": "Cases · identifiers and times only",
    "Bis zum Auflösen; Verweise auf gelöschte Mails entfallen":
        "Until dissolved; references to deleted emails are dropped",
    "Höchstens {count}, die ältesten entfallen": "At most {count}, the oldest are dropped",
}
