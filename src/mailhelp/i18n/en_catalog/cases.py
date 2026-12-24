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
    # 10.4.1 (AP 31)
    "Projekte": "Projects",
    "Laufende Projekte": "Current projects",
    "Projektvorschläge": "Suggested projects",
    "Vorgänge eines Postfachs mit derselben Projektnummer oder demselben Aktenzeichen.":
        "Cases of one mailbox with the same project number or file reference.",
    "Noch keine Projekte. Vorgänge mit derselben Projektnummer werden hier vorgeschlagen.":
        "No projects yet. Cases with the same project number are suggested here.",
    "Vorgänge desselben Postfachs mit derselben Referenz. Gleiche Absender und Themen allein ergeben keinen "
    "Vorschlag.": "Cases of the same mailbox with the same reference. The same senders or topics alone make no "
                  "suggestion.",
    "Ein Projekt bündelt nur Vorgänge eines Postfachs. Es ändert keinen Vorgang, keinen Vorschlag und keinen Termin "
    "und verschickt keine Erinnerung. Abgelehnte Vorschläge und gelöste Zuordnungen erscheinen erst wieder, wenn "
    "sich ihre Belege ändern.": "A project only groups cases of one mailbox. It changes no case, no suggestion and "
                                "no event and sends no reminder. Declined suggestions and removed assignments "
                                "only return once their evidence changes.",
    "Vorgänge ohne Projekt mit der Referenz dieses Projekts.": "Cases without a project that carry this project's "
                                                              "reference.",
    "Die Projekte wurden inzwischen geändert, etwa auf einem anderen Gerät. Bitte die Angaben prüfen und erneut "
    "wählen.": "The projects have changed in the meantime, for example on another device. Please check and choose "
               "again.",
    "Zu viele Projekte; bitte nicht mehr benötigte auflösen.": "Too many projects; please dissolve those no longer "
                                                              "needed.",
    "Zu viele Vorgänge in diesem Projekt.": "Too many cases in this project.",
    "Referenz": "Reference",
    "Referenz {reference}": "Reference {reference}",
    "Projekt {reference}": "Project {reference}",
    "Name des Projekts": "Project name",
    "Name speichern": "Save name",
    "Als Projekt bestätigen": "Confirm as project",
    "Nicht zuordnen": "Do not assign",
    "Zum Projekt hinzufügen": "Add to project",
    "Aus Projekt lösen": "Remove from project",
    "Vorgang hinzufügen": "Add case",
    "Projekt ändern": "Change project",
    "Projekt auflösen": "Dissolve project",
    "Gehört zum Projekt": "Belongs to the project",
    "Vorgänge des Projekts": "Cases of the project",
    "Weitere Vorgänge mit dieser Referenz": "More cases with this reference",
    "Keine Vorgänge mehr.": "No cases left.",
    "Quellen": "Sources",
    "Gefunden in:": "Found in:",
    "keine Quellen mehr": "no sources left",
    "Gemeinsame Absender: {names}": "Shared senders: {names}",
    "Gemeinsame Themen: {names}": "Shared topics: {names}",
    "{count} Vorgänge": "{count} cases",
    "Bitte einen Namen angeben.": "Please enter a name.",
    "Dieses Projekt gibt es nicht (mehr).": "This project does not exist (any more).",
    "Dieser Vorgang lässt sich diesem Projekt nicht zuordnen.": "This case cannot be assigned to this project.",
    "Dieser Vorgang gehört schon zu einem Projekt.": "This case already belongs to a project.",
    "Dieser Vorgang gehört nicht (mehr) zum Projekt.": "This case does not belong to the project (any more).",
    "Projekte · Name, Referenz und Verweise auf Vorgänge": "Projects · name, reference and references to cases",
    "Projekte · nur Kennungen und Zeitpunkte": "Projects · identifiers and times only",
    "Abgelehnte Projektvorschläge": "Declined project suggestions",
    "Bis zum Auflösen; Verweise auf aufgelöste Vorgänge entfallen":
        "Until dissolved; references to dissolved cases are dropped",
}
