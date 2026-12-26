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
