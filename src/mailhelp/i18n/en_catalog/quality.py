"""10.5 (Planung 10.5): AI quality – how fields are backed, steps, context and the evaluation of corrections."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    # 10.5.0 (AP 29)
    "Beleglage": "Evidence",
    "✓ ausdrücklich genannt": "✓ stated explicitly",
    "≈ abgeleitet, nicht wörtlich im Text": "≈ derived, not literally in the text",
    "⚠ widersprüchlich": "⚠ contradictory",
    "– nicht genannt": "– not stated",
    "✎ von dir eingetragen": "✎ entered by you",
    "Quelle nicht mehr lesbar": "Source no longer readable",
    "⚠ {field} widersprüchlich": "⚠ {field} contradictory",
    "Textstelle zeigen": "Show passage",
    "{count} Textstellen zeigen": "Show {count} passages",
    # 10.5.1 (AP 26): steps from running text
    "Wird als Aufgabe mit {count} Unteraufgaben angelegt.": "Will be created as a task with {count} subtasks.",
    "Dieser Dienst kennt keine Unteraufgaben: Die Teilschritte stehen als Liste im Text der Aufgabe.":
        "This service has no subtasks: the steps appear as a list in the text of the task.",
    "Weitere {count} Teilschritte nicht übernommen (höchstens {limit}).":
        "{count} further steps not taken over (at most {limit}).",
    "Alle Teilschritte verwerfen": "Discard all steps",
    # 10.5.2 (AP 30): personal context knowledge
    "Kontextwissen": "Context knowledge",
    "Kontext": "Context",
    "Personen, Einrichtungen und Projekte mit den Namen und Abkürzungen, unter denen sie in deinen Mails "
    "vorkommen.": "People, institutions and projects with the names and abbreviations they go by in your emails.",
    "Nur freigegebenes Wissen fließt in die Analyse ein. Es ergänzt einen Vorschlag um eine Quelle und ändert keine "
    "Angabe; nennt die Mail etwas ausdrücklich, gilt die Mail. Jede Änderung wirkt sofort auf Vorschläge und "
    "Archivfragen.": "Only released knowledge enters the analysis. It adds a source to a proposal and changes no "
                     "field; what the email says explicitly prevails. Every change acts at once on proposals and "
                     "archive questions.",
    "Noch kein Kontextwissen.": "No context knowledge yet.",
    "Das Kontextwissen wurde inzwischen geändert, etwa auf einem anderen Gerät. Bitte die Angaben prüfen und erneut "
    "speichern.": "The context knowledge has changed in the meantime, for example on another device. Please check "
                  "and save again.",
    "Person": "Person",
    "Institution": "Institution",
    "Projekt": "Project",
    "Ein Alias darf höchstens {count} Zeichen lang sein.": "An alias may have at most {count} characters.",
    "Höchstens {count} Aliase je Eintrag.": "At most {count} aliases per entry.",
    "Überall": "Everywhere",
    "Nur Projekt „{name}“": "Only project “{name}”",
    "Gilt überall": "Applies everywhere",
    "Gilt nur im Projekt „{name}“": "Applies only in the project “{name}”",
    "Projekt aufgelöst – wirkt nicht mehr": "Project dissolved – no longer acts",
    "Aliase und Abkürzungen (durch Komma getrennt)": "Aliases and abbreviations (separated by commas)",
    "Beziehung": "Relation",
    "Für die Analyse freigegeben": "Released for the analysis",
    "Nicht freigegeben – wirkt nicht": "Not released – does not act",
    "Von dir angelegt am {date}": "Entered by you on {date}",
    "Alias entfernen": "Remove alias",
    "Nicht mehr verwenden": "Stop using",
    "Für die Analyse freigeben": "Release for the analysis",
    "Ohne Alias wirkt der Eintrag nicht.": "Without an alias the entry does not act.",
    "Eintrag löschen": "Delete entry",
    "Neuer Eintrag": "New entry",
    "Hinzufügen": "Add",
    "Zu viel Kontextwissen; bitte nicht mehr benötigte Einträge löschen.":
        "Too much context knowledge; please delete entries no longer needed.",
    "Unbekannte Art.": "Unknown kind.",
    "Diesen Eintrag gibt es nicht (mehr).": "This entry does not exist (any more).",
    "Diesen Alias gibt es nicht (mehr).": "This alias does not exist (any more).",
    "„{alias}“: {name} – aus deinem Kontextwissen": "“{alias}”: {name} – from your context knowledge",
    "Wer oder was ist hier mit „{alias}“ gemeint: {names}? Ordne die Mail einem Projekt zu oder grenze das "
    "Kontextwissen ein.": "Who or what does “{alias}” mean here: {names}? Assign the email to a project or narrow "
                          "the context knowledge.",
    " oder ": " or ",
    "„{alias}“ nicht eindeutig": "“{alias}” ambiguous",
    "Auch gesucht nach: {names} (aus deinem Kontextwissen)": "Also searched for: {names} (from your context knowledge)",
    "Personen, Einrichtungen und Projekte mit ihren Abkürzungen bestätigen. Nur Freigegebenes ergänzt Vorschläge "
    "und Archivfragen.": "Confirm people, institutions and projects with their abbreviations. Only what you release "
                         "adds to proposals and archive questions.",
    "{p0} Einträge": "{p0} entries",
    "{p0} für die Analyse freigegeben.": "{p0} released for the analysis.",
    "Kontext · Namen, Aliase, Beziehungen und Geltungsbereich": "Context · names, aliases, relations and scope",
    "Bis zum Löschen durch dich": "Until you delete it",
    # 10.5.3 (AP 25): the archive searched by meaning
    "nach Bedeutung gefunden": "found by meaning",
    "Die Suche nach Bedeutung ist gerade nicht verfügbar; gezeigt sind die Treffer der Wortsuche.":
        "The search by meaning is not available right now; shown are the hits of the word search.",
    # 10.5.4 (AP 32): corrections per field
    "Korrekturen je Feld": "Corrections per field",
    "<th>Gruppe</th><th>Feld</th><th>Korrigiert</th><th>Nur Format</th><th>Neue Sachlage</th>"
    "<th>Ohne Vergleichswert</th>": "<th>Group</th><th>Field</th><th>Corrected</th><th>Format only</th>"
                                    "<th>New facts</th><th>No value to compare</th>",
    "{corrected} von {comparable} · {percent} %": "{corrected} of {comparable} · {percent} %",
    "keine vergleichbaren Fälle": "no comparable cases",
    "Noch keine vergleichbaren Vorschläge – es gibt keine Quote.": "No comparable proposals yet – there is no rate.",
    "Konfiguration {stand}": "Configuration {stand}",
    "Konfiguration unbekannt": "Configuration unknown",
    "ohne Datum": "without date",
    "Verglichen werden die erste Fassung der Analyse und die entschiedene Fassung; mehrfaches Ändern zählt einmal. "
    "Nicht in der Quote: Änderungen durch spätere Mails oder ein verlegter Termin (neue Sachlage), fehlende Werte "
    "der Erstfassung, {rejected} abgelehnte Vorschläge und {missing} ohne gespeicherte Erstfassung.":
        "The first version of the analysis is compared with the decided one; changing a field several times counts "
        "once. Not in the rate: changes by later emails or a moved event (new facts), missing values of the first "
        "version, {rejected} rejected proposals and {missing} without a stored first version.",
}
