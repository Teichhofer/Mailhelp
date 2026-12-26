# Mailhelp 10.11 – Kundenrechte und Wiederanlauf

Stand 26. Dezember 2026 · [Versionsplan](Planung-10.11.md) · [Gesamtplan](Planung-bis-11.0.md)

## Arbeitspakete

| Paket | Commit | Testfälle | Grenze |
| --- | --- | --- | --- |
| [B1](Planung-10.11.md#ap-b1) | 10.11.0 · `af7f12d3` | [test_customer_11.py](../tests/web/test_customer_11.py) | Zwei synthetische Instanzen in einem Prozess |
| [B2](Planung-10.11.md#ap-b2) | 10.11.1 · `4d7b81e7` | [test_recovery_11.py](../tests/release/test_recovery_11.py) | Kein Eingriff in den Server |
| [R1](Planung-11.0.md#ap-r1) | 10.11.2 · `23f92b1c` | [upgrade_11.py](../tests/scenarios/upgrade_11.py), [test_upgrade_10.py](../tests/upgrade/test_upgrade_10.py) | Synthetische Bestände |
| [R2](Planung-11.0.md#ap-r2) | 10.11.3 · siehe [11.0](Release-11.0.md) | [test_acceptance_11.py](../tests/e2e/test_acceptance_11.py) | Simulierte Dienste |

Prüfergebnisse und Rückkehr stehen im [Bericht zu 11.0](Release-11.0.md). B1, B2 und R1 führen kein neues Datenformat ein.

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
