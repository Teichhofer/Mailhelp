# Kundenrechte und Wiederanlauf

## Rollen im Betrieb

| Zugriff | Betreiber | Kunde | Demo |
| --- | --- | --- | --- |
| Einladung verwalten | In der verwalteten Instanz | Gesperrt | Keine echte Kundeneinladung |
| Suche, Dokumente, Verlauf | Eigene Instanz | Eigene Instanz | Nur Beispieldaten |
| Gespeicherte Suche | Betreiberprofil | Kundenprofil | Keine Produktivdaten |
| Verbrauch | Punkte und Bewertungsstand | Nur Punkte und zulässige Schätzungen | Beispielwerte |
| Persönlicher Export | Eigene Sitzung und freigegebene Quellen | Eigene Sitzung und freigegebene Quellen | Keine echten Kundenbestände |

Die Einladung ist einmalig. Beim Sperren Kundensitzungen und ausstehende Einladungen widerrufen.
Wartende Webaktionen vor Ausführung erneut prüfen. Ein früher heruntergeladenes ZIP bleibt beim Empfänger.
Die Prüfung in `tests/web/test_customer_11.py` kombiniert zwei getrennte Datenspeicher mit einer Einladung,
einer gespeicherten Suche und einem bei Widerruf noch offenen Download. Die Tests in
`tests/web/test_customer_invitations_96.py` prüfen Ablauf, Parallelzugriff und Wiederholung.

## Wiederanlauf zweier Instanzen

Die Probe in `tests/release/test_recovery_11.py` sichert zwei geschlossene synthetische
Datenverzeichnisse getrennt und prüft neue Arbeitskopien. Maßgeblich für den Server bleiben
[Serverhandbuch](Serverhandbuch.md) und [Vorlagen](../ops/server/). Keine Änderung am Server.

| Daten | Sicherung und Diagnose | Wiederanlauf und Rückkehr |
| --- | --- | --- |
| Mail, Vorschlag, Vorgang, Projekt, Kontext, Wiedervorlage, Entwurf und Warteschlange | JSON je Instanz bei gestopptem Dienst samt Versionen und Schreibnachweisen sichern | Bindung und Version prüfen. Unklare Resultate zuerst beim Anbieter abgleichen. |
| Ansichten, Suchen, Dokumententscheidungen und Originale | `web-personal-views.json`, `web-documents.json` und Anhangsspeicher gemeinsam sichern | Rechte und Prüfsummen prüfen. Suchindizes aus erlaubten Quellen neu aufbauen. |
| Sitzungen und Einladungen | Geschützt je Instanz sichern. Schlüssel getrennt halten. | Vor Freigabe widerrufene Rechte erneut sperren, abgelaufene Einladung verwerfen. |
| Verbrauch, Bewertungsstände und Messdaten | Journal und Einstellungen getrennt von rotierenden Diagnoselogs sichern | Punkte mit Originalbewertung vergleichen. Bei Rückkehr auf alte Leser kompatible Messjournale wiederherstellen. |
| Exportanforderungen und Zwischenspeicher | Nur Arbeitsspeicher. Kein serverseitiges ZIP. | Nach Neustart neu anfordern. Bei Sperre Dienst isolieren und aktive Sitzungen entziehen. |

Bei Abweichung die Instanz offline lassen, Original und Sicherung unverändert halten und in einer
weiteren Kopie prüfen. Die Betriebsprobe ersetzt keinen produktiven Wiederanlauf.
