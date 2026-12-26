# Mailhelp 10.8 – Dokumentenmanagement

Lokaler Arbeitsstand 10.8.4 vom 25. Dezember 2026 · [Plan](Planung-10.8.md) · [Bedienung](Bedienung.md#dokumentenarchiv)

Bisher zeigte Mailhelp Anhänge an der Quellmail und in der Terminvorbereitung.
Die Fassungsauswahl, Kategorien und Verknüpfungen ergänzt das lokale Archiv.
Die fünf Zielstände liegen gemeinsam im Arbeitsverzeichnis. Für keines der Pakete
liegt ein Git-Commit vor. Kein Push, Release oder Deployment.

## Prüfung und Grenzen

Die [Python-Szenarien](../tests/web/test_documents.py) verwenden synthetische Mailzustände.
Der [Browsertest](../ui_tests/test_ui_documents.py) prüft den Weg zur Quelle mit der Tastatur.

| Paket | Ziel | Einzelprüfung | Grenze |
| --- | --- | --- | --- |
| 59 | 10.8.0 | `test_archive_and_expiry` und `test_links_use_existing_protected_routes` bestanden | Keine nachträgliche Texterkennung. Gesucht wird im bereits extrahierten Text. |
| 63 | 10.8.1 | `test_corrections_and_access` bestanden | Wörtliche Begriffe. Mehrdeutiges bleibt offen. |
| 64 | 10.8.2 | `test_versions_and_late_mail` bestanden | Für quellübergreifende Gleichheit wird die Prüfsumme des gespeicherten Originals benötigt. Ein gemeinsamer Dateiname genügt nicht. |
| 66 | 10.8.3 | `test_links_are_independent_and_offer_newer_version` bestanden | Nur lokale Vorschläge und eindeutig zugeordnete Kalendertermine. Versionshinweise verwenden ganze Versionsnummern. |
| 62 | 10.8.4 | `test_contract_and_addendum` und `test_contract_calculation` bestanden | Strukturierte deutschsprachige Klauseln, keine automatische Fortschreibung von Verlängerungen. |

`test_last_copy_and_cleanup` prüft die gemeinsame Nutzung zweier Zustellungen,
die Fristanzeige und das Entfernen der letzten Quelle. Die Einzelprüfung bestand.

## Gesamtabnahme am 25. Dezember 2026

Auf dem lokalen Windows-Rechner mit Python 3.12.10 liefen beide Prüfungen nacheinander.
Der Paketbau erzeugte Quellarchiv und Wheel für 10.8.4.

| Prüfung | Ergebnis |
| --- | --- |
| `python -m devtools.check full --workers 12` | 8.560 bestanden, 1 übersprungen, 22 Warnungen. Alle 57.825 Anweisungen und 15.904 Zweige abgedeckt. Anschließend bestanden alle 5 Lasttests. |
| `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` | 1.285 bestanden, 234 übersprungen, 100 % JavaScript-Blockabdeckung. |
| `test_document_archive` | Archiv, Tastatursuche und Rückweg zur Mail auf Desktop, Mobilgerät und schmalem Bildschirm. Deutsch mit Betreiberrolle, Englisch mit Kundenrolle. |
| `test_real_pdf_and_broken_sibling` | Ein synthetisches PDF bleibt über seinen Text auffindbar, obwohl der benachbarte Anhang beschädigt ist. |
| `test_revoking_one_account_blocks_even_direct_downloads` | Vor der Korrektur antwortete der Download trotz entferntem Postfach mit HTTP 200. Danach antwortet er mit 404. Die zweite berechtigte Quelle bleibt lesbar. |

Die ersten Prüfläufe deckten unter anderem überholte Referenzseiten, einen Konflikt mit der
freigegebenen Themenvorlage und eine zu weit gehende Sperre der Mailansicht auf.
Die freigegebene `topics.yaml` im Projektstamm blieb unverändert. Die Archivvorgaben
stammen bei fehlendem Abschnitt aus der Paketvorlage. Der abschließende Lauf nutzte
einen eigenen temporären Testordner über `MAILHELP_TEST_TEMP`, nachdem Windows
den Zugriff auf den vorherigen Ordner verweigert hatte. Keine Linux-Docker-Abnahme
und keine Auswertung mit einem echten Modell.

## Upgrade und Rückkehr

Vor dem Wechsel Datenverzeichnis und Konfiguration getrennt sichern. Die neuen
Kategorievorgaben aus `src/mailhelp/defaults/topics.yaml` bei Bedarf in die eigene `topics.yaml` übernehmen.
Vorhandene Mails und Originale werden unverändert gelesen. Das Archiv schreibt
lokale Entscheidungen in `web-documents.json` mit Schema 1. Es enthält Prüfsummen,
Kategorien, Beziehungen und Vorschlagsverweise. Es gehört in die private Datensicherung.
Die Bereinigung entfernt Entscheidungen ohne verbleibende Quelle.

Für alle fünf Pakete Mailhelp anhalten, den Programmstand 10.7.6 wiederherstellen und
den neuen Abschnitt `document_categories` aus der laufenden Themenkonfiguration
entfernen. Andere Themenänderungen behalten. Die separate Entscheidungsdatei
geschützt aufbewahren. 10.7.6 kennt sie nicht. Nach dem Neustart Mailansicht und
Originaldownload prüfen. Ein praktischer Rückwechsel wurde nicht durchgeführt.
