"""10.2 follow-ups: personal lead times, escalations and the rolling seven-day view."""

_DE_STAGES = ("Stufen als Tage vor dem Fälligkeitstag und lokale Uhrzeit, durch Komma getrennt, etwa 2d@09:00, "
              "0d@09:00. 0d ist der Fälligkeitstag, -1d der Tag danach (Erinnerung, solange nichts erledigt ist). "
              "Höchstens vier Stufen von -7 bis 30 Tagen; leer erinnert nicht. Standard: ")
_EN_STAGES = ("Stages as days before the due day and a local time, separated by commas, e.g. 2d@09:00, 0d@09:00. "
              "0d is the due day, -1d the day after (a reminder while nothing is done). At most four stages from -7 "
              "to 30 days; empty means no reminder. Default: ")
_RULES = (
    ("Für offene Mails mit Wiedervorlage. ", "For open emails with a follow-up. ", "0d@09:00."),
    ("Für wichtige Mails mit Wiedervorlage. ", "For important emails with a follow-up. ",
     "2d@09:00, 0d@09:00, -1d@09:00."),
    ("Für Aufgaben mit Fälligkeit. ", "For tasks with a due date. ", "1d@09:00, 0d@09:00."),
    ("Für Aufgaben, die die Mail als wichtig nennt. ", "For tasks the email calls important. ",
     "3d@09:00, 1d@09:00, 0d@09:00, -1d@09:00."),
    ("Für Termine. ", "For events. ", "1d@18:00."),
    ("Für Termine, die die Mail als wichtig nennt. ", "For events the email calls important. ",
     "2d@09:00, 1d@18:00."),
)

CATALOG = {
    **{german + _DE_STAGES + default: english + _EN_STAGES + default for german, english, default in _RULES},
    "Erinnert an offene Mails, Aufgaben und Termine nach den Stufen unten, Standard aus. Kanäle und Ruhezeiten "
    "gelten wie unter Benachrichtigungen (Kategorie Wiedervorlagen). Lokale Erinnerungen legen nie einen Eintrag "
    "beim Kalender- oder Aufgabendienst an.":
        "Reminds you of open emails, tasks and events according to the stages below; off by default. Channels and "
        "quiet hours are those under Notifications (category Follow-ups). Local reminders never create an entry "
        "with the calendar or task service.",
    "1 Tag danach": "1 day after",
    "{count} Tage danach": "{count} days after",
    "{count} Tage vorher": "{count} days before",
    "am Fälligkeitstag": "on the due day",
    "Bis zum Entfernen oder mit der gelöschten Mail": "Until removed or deleted with the email",
    "Bitte ein gültiges Datum angeben.": "Please enter a valid date.",
    "Die Erinnerung folgt der Regel für Mails; eigene Stufen lassen sich danach in der Übersicht festlegen.":
        "The reminder follows the rule for emails; you can set your own stages afterwards in the overview.",
    "Die Wiedervorlage wurde inzwischen geändert, etwa auf einem anderen Gerät. Bitte die Angaben prüfen und "
    "erneut wählen.":
        "The follow-up has changed in the meantime, for example on another device. Please check it and choose "
        "again.",
    "Diese Wiedervorlage gibt es nicht mehr.": "This follow-up no longer exists.",
    "Diese Wiedervorlage ist nicht erledigt.": "This follow-up is not done.",
    "Eigene Stufen und Erledigt-Vermerke": "Own stages and done markers",
    "Eigene Stufen, z. B. 2d@09:00, 0d@09:00": "Own stages, e.g. 2d@09:00, 0d@09:00",
    "Erinnerungen an offene Mails, Aufgaben und Termine nach deinen Regeln.":
        "Reminders of open emails, tasks and events according to your rules.",
    "Keine offenen Wiedervorlagen.": "No open follow-ups.",
    "Mail nicht gefunden.": "Email not found.",
    "Mail-Wiedervorlagen": "Email follow-ups",
    "Mit dem zugehörigen Vorgang": "With the related case",
    "Regel verwenden": "Use the rule",
    "Regel {kind}, {importance}": "Rule {kind}, {importance}",
    "Regeln": "Rules",
    "Regeln und Einschalten unter <a href=\"/einstellungen?bereich=benachrichtigungen\">Einstellungen</a>; Kanäle "
    "und Ruhezeiten unter <a href=\"/einrichtung/benachrichtigungen\">Benachrichtigungen</a>.":
        "Rules and switching on under <a href=\"/einstellungen?bereich=benachrichtigungen\">Settings</a>; channels "
        "and quiet hours under <a href=\"/einrichtung/benachrichtigungen\">Notifications</a>.",
    "Regeln und Einschalten unter <a href=\"/einstellungen?bereich=benachrichtigungen\">Einstellungen</a>.":
        "Rules and switching on under <a href=\"/einstellungen?bereich=benachrichtigungen\">Settings</a>.",
    "Stufen bitte als Tage und Uhrzeit angeben, z. B. 2d@09:00, 0d@09:00 oder -1d@09:00 (höchstens vier, -7 bis "
    "30 Tage).":
        "Please give stages as days and a time, e.g. 2d@09:00, 0d@09:00 or -1d@09:00 (at most four, -7 to 30 "
        "days).",
    "Stufen speichern": "Save stages",
    "Telegram, Tagesüberblick, Postfach-Briefings und Wiedervorlage":
        "Telegram, daily overview, mailbox briefings and follow-ups",
    "Uhrzeit (optional)": "Time (optional)",
    "Unbekannte Aktion.": "Unknown action.",
    "Wichtigkeit": "Importance",
    "Wieder öffnen": "Reopen",
    "Wiedervorlage": "Follow-up",
    "Wiedervorlage entfernen": "Remove follow-up",
    "Wiedervorlage für eine Mail": "Follow-up for an email",
    "Wiedervorlage speichern": "Save follow-up",
    "Wiedervorlage · Betreff, Fälligkeit und Wichtigkeit": "Follow-up · subject, due date and importance",
    "Wiedervorlage · nur Verweise und Zeitpunkte": "Follow-up · references and times only",
    "Wiedervorlage: Aufgaben": "Follow-up: tasks",
    "Wiedervorlage: Mails": "Follow-up: emails",
    "Wiedervorlage: Termine": "Follow-up: events",
    "Wiedervorlage: wichtige Aufgaben": "Follow-up: important tasks",
    "Wiedervorlage: wichtige Mails": "Follow-up: important emails",
    "Wiedervorlage: wichtige Termine": "Follow-up: important events",
    "Wiedervorlagen aktivieren": "Enable follow-ups",
    "Wiedervorlagen melden über": "Report follow-ups via",
    "Wiedervorlagen sind ausgeschaltet. Die Vorschau zeigt, was die Regeln planen würden; einschalten unter "
    "Einstellungen → Benachrichtigungen.":
        "Follow-ups are switched off. The preview shows what the rules would plan; switch them on under Settings → "
        "Notifications.",
    "Wiedervorlagen sind lokale Erinnerungen über die Kanäle und Ruhezeiten unter Benachrichtigungen. Nichts hier "
    "legt einen Eintrag beim Kalender- oder Aufgabendienst an.":
        "Follow-ups are local reminders through the channels and quiet hours under Notifications. Nothing here "
        "creates an entry with the calendar or task service.",
    "Zu viele Mail-Wiedervorlagen; bitte erledigte entfernen.": "Too many email follow-ups; please remove done ones.",
    "eigene Stufen": "own stages",
    "erledigt am {when}": "done on {when}",
    "fällig: {when}": "due: {when}",
    "keine Erinnerung": "no reminder",
    "keine weitere Erinnerung geplant": "no further reminder planned",
    "nicht mehr vorhanden": "no longer available",
    "normal": "normal",
    "nächste Erinnerung: {when} (Stufe {number} von {total})": "next reminder: {when} (stage {number} of {total})",
    "wichtig": "important",
    "{when}, {clock}": "{when}, {clock}",
    # 10.2.1: the rolling seven-day overview.
    "Die nächsten sieben Tage": "The next seven days",
    "Montag": "Monday",
    "Dienstag": "Tuesday",
    "Mittwoch": "Wednesday",
    "Donnerstag": "Thursday",
    "Freitag": "Friday",
    "Samstag": "Saturday",
    "Sonntag": "Sunday",
    "Keine Termine, Aufgaben oder Fristen in diesen sieben Tagen.":
        "No events, tasks or deadlines in these seven days.",
    "Nichts geplant.": "Nothing planned.",
    "Rückmeldefristen": "Reply deadlines",
    "Sieben Tage": "Seven days",
    "Stufe {number} von {total}": "stage {number} of {total}",
    "Tag {number} von {total}": "day {number} of {total}",
    "Wiedervorlagen": "Follow-ups",
    "fällig seit {day}": "due since {day}",
    "{count} Aufgabe": "{count} task",
    "{count} Aufgaben": "{count} tasks",
    "{count} Rückmeldefrist": "{count} reply deadline",
    "{count} Rückmeldefristen": "{count} reply deadlines",
    "{count} Wiedervorlage": "{count} follow-up",
    "{count} Wiedervorlagen": "{count} follow-ups",
    "{first} bis {last}": "{first} to {last}",
    "Überfällig": "Overdue",
    "{count} überfällig": "{count} overdue",
}
