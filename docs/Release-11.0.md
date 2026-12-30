# Mailhelp 11.0 – Gesamtabnahme

Stand 26. Dezember 2026 · [Versionsplan](Planung-11.0.md) · [Gesamtplan](Planung-bis-11.0.md) · [Betriebsnachweis](Betrieb.md)

11.0.0 schließt die Reihen 10.1 bis 10.11 ab. Die Version bringt gegenüber 10.11.3 keine neue Funktion, kein neues
Datenformat und keine neuen Schreibrechte. Alle Prüfungen verwenden synthetische Mails und simulierte Dienste.

## R1 – Upgrade und Rückkehr

`python -m tests.scenarios.upgrade_11` bestand am 26. Dezember 2026 mit 10.11.3. Die Probe erzeugt synthetische Bestände mit
10.0.0, 10.0.2 und 10.11.1. Jeder Bestand geht einmal direkt und einmal über die Endstände aller folgenden Reihen auf 10.11.3;
beide Wege enden mit gleichem Inhalt. In allen sechs Fällen öffnete die Ausgangsversion ihre Sicherung danach unverändert.

[`test_upgrade_10.py`](../tests/upgrade/test_upgrade_10.py) unterbricht jede dauerhafte Migration vor und nach dem Ersetzen
der Datei. Ein unlesbarer Bestand wird isoliert. Eine verlorene Anbieterantwort wird vor dem Wiederanlauf abgeglichen.

## R2 – Gemeinsame Abläufe

| Ablauf | Nachweis in [test_acceptance_11.py](../tests/e2e/test_acceptance_11.py) |
| --- | --- |
| Schulausflug | `test_school_versions_and_calendar`: zwei Formularfassungen, Auswahl, Wochenansicht und Terminvorbereitung ohne Kalenderanlage. Einladung, eigene Antwort und geänderte Zeit prüfen [10.3](Release-10.3.md) und [10.4](Release-10.4.md). |
| Verbindungsstörung | `test_outage_and_other_mailbox`: 27 Mails eines Postfachs in einer Gruppe, das andere läuft weiter. Veralteter Telegram-Klick, entzogene Sitzung und unklarer Anbieterstand: [test_acceptance_10.py](../tests/e2e/test_acceptance_10.py), [test_upgrade_10.py](../tests/upgrade/test_upgrade_10.py). |
| Vertragsänderung | `test_contract_and_receipts`: auffälliger Absender, gewählte Fassung, Frist, KI-Nachweis und Entzug des Postfachs |
| Rechteentzug | `test_account_removed_after_opening`, `test_direct_links_after_mailbox_revocation`: Suche, Terminvorbereitung, Export, Mail- und Vorschlagsadresse |
| Rollen und Sprachen | [Browserprüfung](../ui_tests/test_ui_efficiency_11.py): Betreiber deutsch und hell, Kunde englisch und dunkel, je Desktop und Telefon |

Die Abnahme deckte einen Fehler auf: Als freigegeben galten nur IMAP-Postfächer. Elternbriefe aus IServ wären mit der neuen
Prüfung auf den Mail- und Vorschlagsseiten mit 404 beantwortet worden und fehlten bereits im Dokumentenarchiv und im Export.
10.11.3 zählt IServ-Konten zu ihrem Postfach (`test_letters_of_a_configured_iserv_account_stay_visible`).
Weitere Nachbesserungen stehen im [Bericht zu 10.10](Release-10.10.md#nachbesserungen-in-10113).

## Prüfläufe

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.11.3 | `python -m devtools.check full --workers 12` | 8.591 bestanden, 1 übersprungen, 58.376 Anweisungen und 16.108 Zweige zu 100 % abgedeckt. Von den fünf Lasttests überschritt der zur Ergebnislatenz seine Grenze (Median 561 ms, Grenze 500 ms). Im direkten Wechsel mit 10.9.2 überschritt er sie dort in zwei von drei Läufen, mit 10.11.3 in einem von drei. |
| 10.11.3 | Browsersuite | 1.296 bestanden, 234 übersprungen. Ein Test in `test_ui_swipe_decide.py` brach mit `ERR_NO_BUFFER_SPACE` von Windows ab. Die Datei bestand anschließend einzeln. Nach einem Fehler wertet die Suite die JavaScript-Abdeckung nicht aus. |
| 10.11.3 | Auswahl unter Linux in Docker ohne Netz, Benutzer `65532`, Python 3.12.16 | 279 bestanden. Der erste Lauf als `root` scheiterte an einem Test zum Schreibschutz, der für `root` nicht greift. |
| 11.0.0 | `python -m devtools.check full --workers 12`, `ruff`, `mypy` | 8.591 bestanden, 1 übersprungen, 58.376 Anweisungen und 16.108 Zweige zu 100 % abgedeckt. Alle fünf Lasttests bestanden, die Ergebnislatenz lag im Median bei 484 ms (Grenze 500 ms). |
| 11.0.0 | `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` | 1.297 bestanden, 234 übersprungen, 100 % JavaScript-Blockabdeckung |
| 11.0.1 | `python -m devtools.check full --workers 12`, `ruff`, `mypy` | 8.594 bestanden, 1 übersprungen, 58.378 Anweisungen und 16.108 Zweige zu 100 % abgedeckt. Eine fest eingetragene Zahl in `test_service_gaps.py` passte noch nicht zum Fix; nach der Korrektur bestand die Datei einzeln. Vier Lasttests bestanden. Der Test zur Ergebnislatenz lag einmal bei 521 ms und danach dreimal zwischen 421 und 443 ms (Grenze 500 ms). |
| 11.0.1 | Auswahl unter Linux in Docker ohne Netz, Benutzer `65532` | 316 bestanden |
| 11.0.1 | `python -m tests.scenarios.upgrade_11` | Alle sechs Wege und Rückkehrproben bestanden |
| 11.0.3 | `python -m devtools.check full --workers 12`, `ruff`, `mypy` | 8.598 bestanden, 1 übersprungen, 58.386 Anweisungen und 16.112 Zweige zu 100 % abgedeckt. Alle fünf Lasttests bestanden, die Ergebnislatenz lag im Median bei 360 ms (Grenze 500 ms). |
| 11.0.5 | `python -m devtools.check full --workers 12`, `ruff`, `mypy` | 8.600 bestanden, 1 übersprungen, 58.407 Anweisungen und 16.120 Zweige zu 100 % abgedeckt. Alle fünf Lasttests bestanden. |
| 11.0.5 | `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` | 1.306 bestanden, 234 übersprungen, 100 % JavaScript-Blockabdeckung. Im ersten Lauf meldete ein Demo-Test (`test_the_whole_stack_is_decided_key_after_key_in_under_half_a_minute`) eine 404-Antwort im Browser. In 15 Wiederholungen und im zweiten vollständigen Lauf trat sie nicht mehr auf, die Ursache ist nicht geklärt. |
| 11.0.7 | `python -m devtools.check full --workers 12`, `ruff`, `mypy` | 8.629 bestanden, 1 übersprungen, 58.441 Anweisungen und 16.116 Zweige zu 100 % abgedeckt. Alle fünf Lasttests bestanden. |
| 11.0.7 | `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` | 1.306 bestanden, 234 übersprungen, 100 % JavaScript-Blockabdeckung. |

Für 11.0.7 beurteilte Jev 1.16 neun erfundene Mails je dreimal mit und ohne Anhangstext. Dienstplan, Elternbrief,
Behördenschreiben und Tagesordnung im Anhang erkannte es ohne Anhangstext nie sicher als relevant. Mit Anhangstext waren
9 von 12 Antworten relevant und 3 unklar, dann entscheidet das Standardmodell. Vier Gegenbeispiele (Werbung, Rechnung,
Prospekt, AGB) blieben irrelevant. Eine weitergeleitete Lohnsteuerbescheinigung blieb es ebenfalls, dafür fehlt ein Thema.

11.0.1 und 11.0.3 ändern keinen Code der Weboberfläche und liefen ohne Browsersuite.

## 11.0.1 – Fund vor der Auslieferung

Vor dem Wechsel verglich eine Leseprobe den Fingerabdruck der Auswertung mit der Produktionskonfiguration. 11.0.0 berechnete
einen anderen Wert als 10.0.0, weil die Vorlaufzeiten für Wiedervorlagen seit 10.2 mitzählten. Nicht abgeschlossene Mails wären
nach dem Update liegen geblieben. Fertige Mails waren nicht betroffen. Die Upgradeprobe deckte das nicht auf, weil sie feste
Fingerabdrücke verwendet. 11.0.0 wurde deshalb nicht ausgeliefert. Mit 11.0.1 (`528d9793`) sind beide Werte gleich, vier
Regressionstests in [test_fingerprints.py](../tests/upgrade/test_fingerprints.py) sichern das ab.

## 11.0.3 – Modellwechsel

Anlass waren die Verbrauchszahlen der Produktion vom 7. bis 27. Dezember 2026 (nur inhaltsfreie Messdaten): 29 von 151
Zusammenfassungen brachen am Ausgabelimit von 6.000 Tokens ab und wurden mit demselben Limit wiederholt. Alle Vergleiche
liefen mit synthetischen Mails.

**Sprachmodell.** Korpus v5, 68 Mails, je zwei Durchgänge, Stufe Relevanz durch das jeweilige Modell:

| Modell | Mail vollständig richtig (von 136) | Aktion durch „irrelevant“ verloren | USD | Größte Zusammenfassung in Tokens |
| --- | --- | --- | --- | --- |
| `deepseek/deepseek-v4.1-flash` (bisher) | 119 | 1 | 0,24 | 2.615 |
| `deepseek/deepseek-v4.1-flash-1017` | 123 | 0 | 0,18 | 2.044 |
| **`deepseek/deepseek-v4.1-flash-1214`** | 119 | 0 | 0,13 | 897 |
| `openai/gpt-6-luna` (nur über Amazon Bedrock) | 111 | 0 | 0,16 | 225 |
| `anthropic/claude-haiku-5.5` | 97 | 11 | 0,42 | 771 |

**Jev.** 94 Mails aus Korpus und Demo, je zwei Durchgänge, 124 Antworten zu relevanten Mails. Alle Fassungen erkannten
62 von 62 irrelevanten Antworten:

| Vorgaben | Version | Relevant | Unklar | Fälschlich irrelevant | Zusätzliches Thema |
| --- | --- | --- | --- | --- | --- |
| bis 8.9.4 (Serverstand) | 1.13 | 116 | 4 | 4 | 2 |
| bis 8.9.4 (Serverstand) | 1.16 | 114 | 8 | 2 | 19 |
| ab 8.9.5 | 1.13 | 110 | 14 | 0 | 10 |
| **ab 8.9.5** | **1.16** | 111 | 13 | 0 | 20 |

**Freigabelauf** nach [Bewertungsvertrag 5](Bewertungsvertrag-v5.md) mit `mailhelp-evaluate`, je 263 Aufrufe. Das Gate bestand
im ersten Nachher-Lauf, die Baseline ist `quality-reports/prompt-baseline-11.0.json`:

| | Vorher | Nachher |
| --- | --- | --- |
| Aufgaben / Termine erkannt | 20 von 20 / 51 von 51 | 20 von 20 / 51 von 51 |
| Falsche Termine / falsche Fakten | 2 / 2 | 2 / 0 |
| Relevanz mit genau passenden Themen | 63 von 68 | 58 von 68 |
| Ausgabe-Tokens / USD | 124.658 / 0,095 | 75.916 / 0,045 |

Grenzen: Die Testmails sind kürzer als viele echte Mails, kein Vergleichslauf erreichte das Ausgabelimit. Dass Abbrüche
seltener werden, muss der Betrieb zeigen. Zusammenfassungen wurden auf Daten und Fristen geprüft, nicht auf ihren Stil.

Zur Rückkehr auf 11.0.1 gehört auch die gesicherte `prompts.yaml`: Ältere Versionen lehnen `output_token_retry` ohne
`system_prompt` beim Start ab.

## Zuordnung der 38 Funktionen

Jede Zeile nennt einen Funktionscommit und ein Testbeispiel daraus. 10.8 und 10.9 liegen in einem gemeinsamen Commit; die im
Plan vorgesehene Trennung je Paket fehlt für diese acht Nummern.

| AP | Funktion | Version | Commit | Test |
| --- | --- | --- | --- | --- |
| [03](Planung-10.1.md#ap-03) | Verbindungen für jedes Postfach getrennt prüfen | [10.1.0](Release-10.1.md) | `8334499d` | [test_mailbox_101.py](../tests/web/test_mailbox_101.py) |
| [06](Planung-10.1.md#ap-06) | Verarbeitungshistorie einer Mail über alle Versuche zeigen | [10.1.1](Release-10.1.md) | `e265fdf6` | [test_attempts_101.py](../tests/services/test_attempts_101.py) |
| [05](Planung-10.1.md#ap-05) | Lücken in der Mailverarbeitung erkennen | [10.1.2](Release-10.1.md) | `138d3a98` | [test_inventory_101.py](../tests/web/test_inventory_101.py) |
| [01](Planung-10.1.md#ap-01) | Alle aktiven Probleme mit Auswirkung und Lösung bündeln | [10.1.3](Release-10.1.md) | `4324be82` | [test_failure_groups_99.py](../tests/web/test_failure_groups_99.py) |
| [04](Planung-10.1.md#ap-04) | Bei längerem Verbindungsausfall gezielt warnen | [10.1.4](Release-10.1.md) | `8abaabeb` | [test_runtime.py](../tests/notifications/test_runtime.py) |
| [09](Planung-10.1.md#ap-09) | Bestätigte Änderungen kontrolliert zurücknehmen | [10.1.5](Release-10.1.md) | `464e026b` | [test_correction_101.py](../tests/web/test_correction_101.py) |
| [22](Planung-10.2.md#ap-22) | Persönliche Vorlaufzeiten und Eskalationen festlegen | [10.2.0](Release-10.2.md) | `ee22c047` | [test_follow_ups_102.py](../tests/notifications/test_follow_ups_102.py) |
| [16](Planung-10.2.md#ap-16) | Eine rollierende Siebentageübersicht anbieten | [10.2.1](Release-10.2.md) | `ba605278` | [test_week_overview_102.py](../tests/web/test_week_overview_102.py) |
| [24](Planung-10.3.md#ap-24) | Gesendete Nachrichten in den Verlauf einbeziehen | [10.3.0](Release-10.3.md) | `baf63470` | [test_sent_messages_103.py](../tests/services/test_sent_messages_103.py) |
| [23](Planung-10.3.md#ap-23) | Den verfügbaren Mailverlauf in die Analyse einbeziehen | [10.3.1](Release-10.3.md) | `6812d7d2` | [test_conversation_103.py](../tests/services/test_conversation_103.py) |
| [27](Planung-10.3.md#ap-27) | Widersprüche zwischen Nachrichten auflösen oder vorlegen | [10.3.2](Release-10.3.md) | `980101a4` | [test_corrections_103.py](../tests/services/test_corrections_103.py) |
| [19](Planung-10.4.md#ap-19) | Offene Vorgänge mit Quellen und Fristen zusammenführen | [10.4.0](Release-10.4.md) | `de3fd6ed` | [test_cases_104.py](../tests/web/test_cases_104.py) |
| [31](Planung-10.4.md#ap-31) | Projekte aus wiederkehrenden Zusammenhängen erkennen | [10.4.1](Release-10.4.md) | `3650ae66` | [test_projects_104.py](../tests/web/test_projects_104.py) |
| [29](Planung-10.5.md#ap-29) | Die Beleglage je erkanntem Feld anzeigen | [10.5.0](Release-10.5.md) | `37ab9450` | [test_field_evidence_105.py](../tests/web/test_field_evidence_105.py) |
| [26](Planung-10.5.md#ap-26) | Unteraufgaben aus Fließtext vorschlagen | [10.5.1](Release-10.5.md) | `f1fda78a` | [test_task_steps_105.py](../tests/web/test_task_steps_105.py) |
| [30](Planung-10.5.md#ap-30) | Persönliches Kontextwissen verwalten | [10.5.2](Release-10.5.md) | `bc51a7e5` | [test_context_105.py](../tests/web/test_context_105.py) |
| [25](Planung-10.5.md#ap-25) | Das Mailarchiv nach Bedeutung durchsuchen | [10.5.3](Release-10.5.md) | `23879eb0` | [test_meaning_corpus_105.py](../tests/evaluation/test_meaning_corpus_105.py) |
| [32](Planung-10.5.md#ap-32) | Korrekturen der KI-Vorschläge je Feld auswerten | [10.5.4](Release-10.5.md) | `4efd7fe7` | [test_field_corrections_105.py](../tests/web/test_field_corrections_105.py) |
| [42](Planung-10.6.md#ap-42) | Wochen- und Monatskalender mit Vorschlägen anzeigen | [10.6.0 bis 10.6.3](Release-10.6.md) | `07151c85`, `26272e16`, `47f0ccaa`, `e6345771` | [test_calendar_week_106.py](../tests/web/test_calendar_week_106.py) |
| [45](Planung-10.6.md#ap-45) | Termine ihren Quellen zuordnen und vorbereiten | [10.6.4 bis 10.6.5](Release-10.6.md) | `aaafeef7`, `82886999` | [test_event_context_site_106.py](../tests/web/test_event_context_site_106.py) |
| [47](Planung-10.7.md#ap-47) | Helle, dunkle und automatische Darstellung anbieten | [10.7.0](Release-10.7.md) | `265f51b0` | [test_personal_theme_107.py](../tests/web/test_personal_theme_107.py) |
| [48](Planung-10.7.md#ap-48) | Navigation individuell sortieren | [10.7.1](Release-10.7.md) | `f31d5b8a` | [test_personal_navigation_107.py](../tests/web/test_personal_navigation_107.py) |
| [46](Planung-10.7.md#ap-46) | Die Startseite aus persönlichen Karten zusammenstellen | [10.7.2](Release-10.7.md) | `885da668` | [test_personal_start_107.py](../tests/web/test_personal_start_107.py) |
| [51](Planung-10.7.md#ap-51) | Tippfehler tolerieren und Treffer nach Relevanz ordnen | [10.7.3](Release-10.7.md) | `f406dc84` | [test_search_ranking_107.py](../tests/web/test_search_ranking_107.py) |
| [50](Planung-10.7.md#ap-50) | Suchanfragen und Filter persönlich speichern | [10.7.4](Release-10.7.md) | `8858fea1` | [test_saved_searches_107.py](../tests/web/test_saved_searches_107.py) |
| [58](Planung-10.7.md#ap-58) | Eine vereinfachte Bedienung anbieten | [10.7.5](Release-10.7.md) | `5414440c` | [test_simple_view_107.py](../tests/web/test_simple_view_107.py) |
| [59](Planung-10.8.md#ap-59) | Ein durchsuchbares Dokumentenarchiv aufbauen | [10.8.0](Release-10.8.md) | `c883c90c` | [test_documents.py](../tests/web/test_documents.py) |
| [63](Planung-10.8.md#ap-63) | Dokumente automatisch kategorisieren | [10.8.1](Release-10.8.md) | `c883c90c` | [test_documents.py](../tests/web/test_documents.py) |
| [64](Planung-10.8.md#ap-64) | Dokumentversionen erkennen und vergleichbar machen | [10.8.2](Release-10.8.md) | `c883c90c` | [test_documents.py](../tests/web/test_documents.py) |
| [66](Planung-10.8.md#ap-66) | Dokumentfassungen mit Aufgaben und Terminen verknüpfen | [10.8.3](Release-10.8.md) | `c883c90c` | [test_documents.py](../tests/web/test_documents.py) |
| [62](Planung-10.8.md#ap-62) | Verträge und mögliche Kündigungsfristen erkennen | [10.8.4](Release-10.8.md) | `c883c90c` | [test_documents.py](../tests/web/test_documents.py) |
| [73](Planung-10.9.md#ap-73) | Absendernamen und tatsächliche Absenderadresse abgleichen | [10.9.0](Release-10.9.md) | `c883c90c` | [test_privacy_109.py](../tests/web/test_privacy_109.py) |
| [70](Planung-10.9.md#ap-70) | Übertragene Datenarten je KI-Aufruf offenlegen | [10.9.1](Release-10.9.md) | `c883c90c` | [test_privacy_109.py](../tests/web/test_privacy_109.py) |
| [69](Planung-10.9.md#ap-69) | Persönliche Daten vollständig exportieren | [10.9.2](Release-10.9.md) | `c883c90c` | [test_privacy_109.py](../tests/web/test_privacy_109.py) |
| [80](Planung-10.10.md#ap-80) | Einsparungen durch Vorfilter und Wiederverwendung ausweisen | [10.10.0](Release-10.10.md) | `e5892f33` | [test_efficiency.py](../tests/web/test_efficiency.py) |
| [82](Planung-10.10.md#ap-82) | Ungewöhnlich hohen Verbrauch frühzeitig melden | [10.10.1](Release-10.10.md) | `757c5d6f` | [test_efficiency.py](../tests/web/test_efficiency.py) |
| [84](Planung-10.10.md#ap-84) | Ungewöhnlich langsame Verarbeitung erkennen | [10.10.2](Release-10.10.md) | `bb248d05` | [test_efficiency.py](../tests/web/test_efficiency.py) |
| [78](Planung-10.10.md#ap-78) | Modelle abhängig von der Schwierigkeit auswählen | [10.10.3](Release-10.10.md) | `6fea0e9c` | [test_efficiency.py](../tests/web/test_efficiency.py) |

B1 ist `af7f12d3`, B2 `4d7b81e7`, R1 `23f92b1c`, R2 `cdeec807`.

## Grenzen

- Die Qualität der KI-Ergebnisse ist zuletzt mit 10.5.6 an einem echten Modell geprüft. Für die Modellwahl nach Schwierigkeit
  gibt es keinen Lauf mit echten Modellen. Sie ist ausgeschaltet, solange sie niemand einrichtet.
- Ansicht und gespeicherte Suchen gelten je Rolle, nicht je Person.
- Die Browserprüfung lief unter Windows. Unter Linux lief die unten genannte Auswahl der Python-Tests.
- Es wurden keine echten Termine oder Aufgaben zu Testzwecken angelegt.

## Upgrade und Rückkehr

1. Dienst anhalten, Daten, Konfiguration und Compose-Dateien sichern und die Prüfsummen vergleichen.
2. Neues Image gegen eine schreibgeschützte Kopie der Daten und die aktive Konfiguration prüfen, dann nach dem
   [Serverhandbuch](Serverhandbuch.md) wechseln. Neue Einstellungen haben Standardwerte. Eine Anpassung ist nicht nötig.
3. Zur Rückkehr den Dienst anhalten und den neuen Bestand getrennt sichern. Entscheidungen, Schreibergebnisse und
   Rechteänderungen seit dem Wechsel abgleichen. 10.0.0 liest seine Sicherung unverändert. Neuere Felder in Mail-, Vorschlags-
   und Messdaten kann es ablehnen, deshalb den gesicherten Bestand in einer Kopie prüfen und erst nach dem Abgleich
   übernehmen. Bei unklarem Schreibergebnis nichts wiederholen. Je Reihe gelten zusätzlich die Hinweise der verlinkten Berichte.

## Ausgelieferter Stand

11.0.7 läuft seit dem 30. Dezember 2026, etwa 06:34 UTC, auf Produktion, Demo und `kunde` ([Betriebsnachweis](Betrieb.md)).
Quellstand ist `c0790e2ef4804c07d09886de49b2b5796d4e95c9`. SHA-256 der Artefakte, gebaut wie bei 11.0.3:

| Artefakt 11.0.7 | SHA-256 |
| --- | --- |
| Wheel | `0fd0ce497e1901b19cb36001c085fe46d40c61df10e64796f0ea3eb3eb30ef0b` |
| sdist | `ff3c8d5a347726a754806fa156d94706d09dc70b5bd5860173a5ba55a9a109d8` |
| Server-Quellarchiv | `88c425912b4ee06e1cde49a1c7402220d089f86f907f1370e0f484c347c7f752` |
| Docker-Image-ID | `af01b263c34820b9f11d7d8ce32a0827ddd605ab7bca87c0f5cf8fd37ad2be47` |

Vorher lief 11.0.5 vom 28. bis 30. Dezember 2026. Quellstand ist `ff66c03e5463c8267f3345ab15c618d3300dc078`. SHA-256 der Artefakte, gebaut wie bei 11.0.3:

| Artefakt 11.0.5 | SHA-256 |
| --- | --- |
| Wheel | `646c1baf3b0daa5d568fc80dde892132b2add31ffdd29efe31ff227780d99148` |
| sdist | `c838a6e2775036cd1785f69bf9c966484c91bbde8625b6ce0ae47e8ea8bf36fc` |
| Server-Quellarchiv | `a01416b4db97bc48279e017a76d27278271f13de23f9cfeeeb3009ee194e428d` |
| Docker-Image-ID | `1f6f666487ad47fd88d0686d1f64b1e125e2ceece3ae81f5aa1aaebe6e900dbb` |

Davor lief 11.0.3 am 28. Dezember 2026. Quellstand ist
`d56c6037e01a9705fdbf379ed218bf7226df1922`, Wheel und sdist entstanden mit `python -m hatchling build` aus dem Git-Archiv
dieses Commits. SHA-256 der Artefakte:

| Artefakt 11.0.3 | SHA-256 |
| --- | --- |
| Wheel | `9df5b610aa50b6ff6e0dfc935661229fa408d54d8036c786f158605791aa6b2a` |
| sdist | `a4c08c63df487a3524a44caeb638acd9c64a7a402560d8a7a72d39e56d0e418c` |
| Server-Quellarchiv | `337b9c2702fa71ad40f21d75bd47111597d4756c0885303af08d21179b31efff` |
| Docker-Image-ID | `40d1d28eaebcf0680e413d7da70f38a18b284c8952979437b4123f82c16d25ed` |

Davor lief 11.0.1 vom 26. bis 28. Dezember 2026. R3 ist `6721dbe2`,
der damals ausgelieferte Quellstand `528d979332757987bcb524cfaef8cee05c4cb804`. Wheel und sdist entstanden mit
`python -m hatchling build` aus dem Git-Archiv dieses Commits. SHA-256 der Artefakte:

| Artefakt 11.0.1 | SHA-256 |
| --- | --- |
| Wheel | `307d456cd88d6db9fd89fdfaa38b646f4a54606435bc8c8ad42d70af7f4c6de5` |
| sdist | `6d2b36b700c7d02ecea39bddad6b31c18a797e021710f66478f3d563dd9f63ad` |
| Server-Quellarchiv | `1e7773c6c4ab1292873a6402a034db7cbf2f6e3ded817b28b9c00359a386ae66` |
| Docker-Image-ID | `9593f3d56dda9a056b8816c843c1fd59fb3f2fffd5a6e82828d8ce4a46e1bab1` |
