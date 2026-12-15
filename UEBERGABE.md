# Übergabe: Mailhelp 7.7.6 abschließen und 7.8 umsetzen

Stand 17. November 2026. Geschrieben für einen Agenten, der diese Arbeit im selben Checkout
(`c:\Users\User\Documents\Projekte\mailhelp\Mailhelp`, Windows 11, Branch `main`) fortsetzt. Diese Datei
ist eine Arbeitsnotiz: nicht committen, nach Abschluss löschen.

## 1. Auftrag des Nutzers

1. 7.7 vollständig abschließen (offen ist nur der Commit von 7.7.6, siehe Abschnitt 3).
2. Danach **den Plan für 7.8 umsetzen**, und zwar in der **dann neuesten Fassung** von
   `docs/Planung-7.8.md`. Die Datei ist unversioniert und wurde von einer anderen Sitzung geschrieben;
   sie kann sich noch ändern. Vor Beginn neu lesen.
3. Gepusht wird nur auf ausdrückliche Bitte. `main` ist derzeit 8 Commits vor `origin/main`
   (6029f36 … c7612bf, 7.6.1 bis 7.7.5).

## 2. Verbindliche Regeln (Kurzfassung von `AGENTS.md`, unbedingt ganz lesen)

- **100 % Zeilen- und Branch-Abdeckung**, keine Coverage-Ausschlüsse, keine wirkungslosen Tests.
- **Jeder Bugfix** braucht einen Regressionstest, der vorher scheitert und danach besteht.
  Nachweis: Fix per `git stash push <datei>` kurz entfernen, Test rot sehen, `git stash pop`.
- **Jeder Commit** auf `main` erhöht die Patchversion in `pyproject.toml` **und**
  `src/mailhelp/__init__.py`, trägt die Änderung in `CHANGELOG.md` ein (oben) und hält `README.md`
  (Zeile `**Version:** …` plus kurzer Absatz) aktuell. Bei Verhaltensänderung auch
  `Mailhelp-Projektspezifikation.md` (Abschnitt „Ergänzung 7.x“ ganz oben) und Konfigurationsbeispiele.
- Prompts in `prompts.yaml`, Themen in `topics.yaml`, Einstellungen in `config.yaml`, Geheimnisse nie
  im Code oder in Logs.
- Vor jedem Schreibzugriff auf Kalender/Todoist: ausdrückliche, versionsbezogene Bestätigung.
  Webaktionen: Sitzung, CSRF, Versionsprüfung, Idempotenzschlüssel.
- Mailinhalte und LLM-Ausgaben sind nicht vertrauenswürdig.
- Tests nur mit simulierten Diensten und synthetischen Daten.
- Commit-Nachrichten enden mit
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` (bzw. dem eigenen Modellnamen).

## 3. Sofort zu erledigen: 7.7.6 committen

Alle Änderungen für 7.7.6 liegen im Arbeitsbaum (nicht committet):
`CHANGELOG.md`, `README.md`, `docs/Bedienung.md`, `docs/Planung-7.7.md`, `docs/Release-7.7.md`,
`irrelevant-senders.example.json`, `pyproject.toml`, `src/mailhelp/__init__.py`,
`src/mailhelp/helpdocs/manifest.json`, `src/mailhelp/helpdocs/sections.json`.

- `python -m devtools.check full --workers 12` ist **grün** (5.881 Tests, 100 %, Lasttests bestanden).
- Die Browsersuite lief zum Zeitpunkt dieser Übergabe noch (Log:
  `C:\Users\User\AppData\Local\Temp\claude\fff70b2cd68fbc38\465b3fe4-2e94-41f5-97a8-e6b0f8b2c068\scratchpad\ui776.log`).
  Ergebnis prüfen; falls unklar, erneut laufen lassen:
  `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` (erwartet: 963 bestanden, 234 übersprungen).
- Dann in `docs/Release-7.7.md` am Ende einen Block „**Prüfung 7.7.6:**“ wie bei 7.7.5 ergänzen
  (Zahlen beider Läufe) und **nur diese Dateien** stagen (nicht `docs/Planung-7.8.md`, nicht diese
  Datei):

```bash
git add CHANGELOG.md README.md docs/Bedienung.md docs/Planung-7.7.md docs/Release-7.7.md \
  irrelevant-senders.example.json pyproject.toml src/mailhelp/__init__.py src/mailhelp/helpdocs
git commit -m "Mailhelp 7.7.6: Abschluss von 7.7" -m "…" -m "Co-Authored-By: …"
```

## 4. Was in 7.6 und 7.7 entstanden ist (zur Orientierung)

| Version | Inhalt | Wichtige Dateien |
| --- | --- | --- |
| 7.6.1 | Demo-Mails ohne Rückfragen, Bestand über OpenRouter neu erzeugt | `devtools/demo/mails.py`, `src/mailhelp/defaults/demo/standard-v1/`, `tests/release/test_demo_flow.py`, `tests/fakes/demo_questions.py` |
| 7.6.2 | Tasten `1`/`2`, Sprung zur nächsten Karte, Demo-Tastenhinweis, „Demo zurücksetzen“ | `web/static/dialogs.js`, `web/demo_site.py` |
| 7.6.3 | Bugfix Lasttest: Outbox liest keine Versionsdateien; `store.inventory()` | `telegram/outbox.py`, `state_names.is_proposal_snapshot`, `persistence/storage.py`, `proposals/proposal_reconciliation.py` |
| 7.7.1 | Schema 3 `IrrelevantSenders` (Listen bleiben, neu `rules`, `headers`), `ListSignals`, Auswerter `prefilter()` | `domain/relevance.py`, `mailbox/sender_filter.py`, `mailbox/mime.extract_list_signals` |
| 7.7.2 | Pipeline: VIP/Sperre/Kopfzeilen vor dem LLM, `MailState.prefilter_rule`, `prefilter-hits.json` | `processing/mail_pipeline.py`, `review/explanation.py` |
| 7.7.3 | Seite `/einstellungen/absender`, `RuleChange`, Mailseiten-Knöpfe, Telegram „Absender immer ignorieren“ + Rückgängig | `web/sender_site.py`, `web/sender_pages.py`, `config/configuration.py`, `telegram/update_handling.py` |
| 7.7.4 | Kopfzeilen-Vorfilter aus/Probelauf/an, Verteiler-Ausnahmen, `list_key()` | wie 7.7.3, `domain/relevance.list_key` |
| 7.7.5 | Regelhinweise unter Lernen → Vorschläge, Abschnitt „Vorfilter“ in `/auswertung` | `review/prefilter_hints.py`, `web/prefilter_stats.py`, `web/proposal_evaluation_*.py`, `config/runtime_settings.LearningSettings` |

Abweichungen vom Plan und Abnahme stehen in `docs/Release-7.6.md` und `docs/Release-7.7.md`.

## 5. Prüfablauf

1. Gezielte Tests während der Arbeit, z. B.
   `python -m pytest tests/web/test_web_senders.py -q --no-cov -n 4`.
2. Schnell die gesamte Suite ohne Abdeckung:
   `python -m pytest tests -q --no-cov -n 12 --ignore=tests/services/test_load_action_start.py --ignore=tests/services/test_load_result_latency.py`
   (Lasttests parallel zu anderen Tests sind unzuverlässig; `devtools.check` führt sie getrennt aus.)
3. Vor jedem Commit: `python -m devtools.check full --workers 12` (≈ 10 Min., baut auch das Paket),
   **danach** `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` (≈ 8,5 Min.).
   **Nie gleichzeitig**, und **während eines Laufs keine Dateien ändern** (sonst falsche Fehler).
   Beide lange Läufe im Hintergrund starten und auf die Benachrichtigung warten.
4. `mypy src/mailhelp` ist nicht Teil von `devtools.check`; trotzdem sauber halten.
   `ruff check` meldet ~19 ältere E501-Zeilen; neue Zeilen ≤ 120 Zeichen halten.

## 6. Häufige Stolpersteine (alle so aufgetreten)

- **Englische Texte:** Jeder literale `tr("…")`/`de("…")`-Aufruf braucht einen Eintrag in
  `src/mailhelp/i18n/en.py` mit gleichen Platzhaltern
  (`tests/unit/test_i18n.py::test_every_literal_text_has_an_english_entry_with_the_same_placeholders`).
  Fehlende Einträge auflisten:
  `python -c "import sys; sys.path.insert(0,'.'); from tests.unit.test_i18n import _literal_calls; from mailhelp.i18n.en import EN; print([x for x in sorted(_literal_calls()) if x not in EN])"`.
  Neue Einträge als Block mit Kommentar `# … (7.8.x)` vor die schließende `}` setzen; lange Zeilen
  mit dem Formatierer aus Abschnitt 8 umbrechen. Werte, die über eine Variable an `tr()` gehen
  (Labels in Dicts), brauchen ebenfalls Einträge.
- **Gespeicherte Texte** (Ergebnis- und Telegram-Meldungen) mit `de()` erzeugen; angezeigt werden sie
  über `i18n.stored()` in der Lesersprache.
- **Golden-Seiten:** Änderungen an `app.css`/JS ändern die Asset-Prüfsummen. Neu schreiben mit
  `MAILHELP_UPDATE_GOLDEN=1 python -m pytest tests/golden/test_frozen_output.py -q --no-cov` und den
  Diff prüfen (nur gewollte Änderungen).
- **Schema-Snapshots** nach Modelländerungen: `python tests/upgrade/test_schema_snapshots.py`; neue
  persistierte Modelle in `persistence/schemas.py` und in `tests/unit/test_model_boundaries.py`
  eintragen.
- **Hilfeindex** nach Doku- oder Versionsänderung: `python -m devtools.help_index`.
- **Einstellungs-/Seiteninventar** (`docs/Pruefung-Dokumentation-7.0.md`): bei neuen Einstellungen
  oder GET-Seiten `python -m devtools.inventory` ausführen; neue Einstellungen zusätzlich in
  `docs/Web-Einstellungen.md` und `config.example.yaml` beschreiben.
- **Bedienungsanleitungen:** fett gesetzte Bedienelemente (`**…**`) müssen wörtlich in der Anwendung
  vorkommen (`tests/release/test_guides.py`).
- **Schichten:** `tests/unit/test_layers.py` erlaubt Importe nur abwärts (`domain` < `config` <
  `mailbox` < `review` < `web`/`telegram`). `config` darf aus `mailbox` nur `sender_filter` importieren.
- **Tests teilen Hilfen nur über `tests/fakes/`**, nie über andere Testmodule.
- **Zeilenenden:** Viele Dateien haben CRLF. Mit dem Edit-Werkzeug oder dem Ersetzungsskript aus
  Abschnitt 8 arbeiten; `sed -i` auf Mehrzeilen-Mustern und Bash-Heredocs mit `\\n`/`\r` in Python-Code
  haben Dateien beschädigt. Python-Skripte lieber als Datei schreiben und ausführen.
- **`git status`:** `docs/Planung-7.8.md` gehört der anderen Sitzung (mailhelp-78). Immer einzeln
  stagen, nie `git add -A`.
- **Paketvergleich** `tests/release/test_release_package.py::test_built_artifacts_exclude_private_runtime_files`
  scheitert bei reinen `pytest`-Läufen, wenn das zuletzt gebaute Paket veraltet ist; `devtools.check`
  baut neu und ist maßgeblich.
- **Lasttest** `test_load_result_latency` (Grenze 500 ms Median): seit 7.6.3 bei ≈ 380–450 ms. Bei
  einem Ausreißer einzeln wiederholen; bei echter Verlangsamung profilieren (Ursache in 7.6.3 war
  ein unnötiges Lesen aller Vorschlagsdateien im Hauptthread).
- **Demo-Bestand:** Neu erzeugen kostet einen OpenRouter-Lauf (`python -m devtools.demo.dataset
  --env .env --output <scratch>`; erst in ein Zwischenverzeichnis, prüfen, dann übernehmen).
  Freigegeben ist ein solcher Lauf für Demo-Daten, an das Modell gehen nur synthetische Mails;
  Budget etwa 1 USD je Lauf. 7.8 Paket D (englischer Bestand) braucht genau so einen Lauf.

## 7. Hinweise für 7.8

- Plan lesen: `docs/Planung-7.8.md` (Pakete A–I, Prüfmatrix Abschnitt 9). Er ist umfangreich;
  sinnvoll ist je Paket ein Patch 7.8.x mit vollständiger Prüfung.
- **Vorhandene Bausteine:**
  - Sprachkern `mailhelp.i18n`: `tr`, `de`, `stored`, `use_locale`, `negotiate`.
  - Sprachlink `/sprache?wert=en`, Cookie `mailhelp_lang`.
  - Demo: `app/demo.py`, `web/demo_site.py` (`DEMO_TEXTS`/`DEMO_LABELS`, `KEYS_HINT`, `AGAIN`),
    `runtime/demo_dataset.py` (`packaged()`, `verify()`, `install()`), `runtime/demo_visitors.py`,
    `runtime/demo_answers.py`.
  - Demo-Generator: `devtools/demo/dataset.py` und `devtools/demo/mails.py` (deutsch, 30 Mails).
  - Hilfe: `devtools/help_index.py`, `src/mailhelp/helpdocs/`.
- Aus 7.7 offen und für 7.8 relevant: Die Erklärung „So wurde diese Mail verarbeitet“
  (`review/explanation.py`) und die gespeicherten Vorfilter-Begründungen sind noch nicht zweisprachig.
- **Deutscher Bestand (Plan 7.8, Abschnitt 5.1):** Die Planzahlen stimmen mit `standard-v1` überein:
  9 relevante Mails (01–09), 21 irrelevante (10 „Black Week“ plus 11–30), 6 Termine und 4 Aufgaben,
  alle ohne Rückfrage. `tests/release/test_demo_flow.py` sichert das ab.

## 8. Hilfsskripte (Scratchpad, bei Bedarf neu anlegen)

Ersetzungshilfe mit Erhalt der Zeilenenden (`sub.py`):

```python
from pathlib import Path


def sub(path, old, new, count=1):
    p = Path(path)
    s = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in s else "\n"
    t = s.replace("\r\n", "\n")
    assert t.count(old) == count, (path, old[:80], t.count(old))
    t = t.replace(old, new)
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
```

Formatierer für den englischen Katalog: Liegt unter
`C:\Users\User\AppData\Local\Temp\claude\fff70b2cd68fbc38\465b3fe4-2e94-41f5-97a8-e6b0f8b2c068\scratchpad\fmt_en.py`.
Aufruf `python <pfad>\fmt_en.py "    # <Kommentarzeile des neuen Blocks>"` formatiert alle Einträge ab
diesem Kommentar auf höchstens 120 Zeichen um (implizite Stringverkettung). Falls die Datei fehlt:
Einträge von Hand umbrechen und mit `ruff check src/mailhelp/i18n/en.py` prüfen.
