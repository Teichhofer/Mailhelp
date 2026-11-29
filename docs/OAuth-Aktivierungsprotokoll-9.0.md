# Zentrales Aktivierungsprotokoll für Mailhelp 9.0

Stand: 28. November 2026. Protokoll zu [Planung 9.0](Planung-9.0.md), AP2; mit 9.0.1 an alle lokalen
Anmeldewege angeschlossen ([Release 9.0](Release-9.0.md)). Noch nicht auf dem Server ausgeliefert.

## Versionen und Berechtigungsgrenzen

`POST /intern/providers` meldet `activation_protocols: [1, 2]`. Ein neuer
Anmeldeauftrag wählt ausdrücklich `activation_protocol: 2` bei `/intern/start`.
Nicht unterstützte Werte werden vor dem Speichern eines Auftrags oder Secrets
abgelehnt. Ein alter Auftrag hat Protokoll 1 und darf nicht nachträglich als
Autorisierung für Protokoll 2 verwendet werden. Protokoll-2-Aufträge dürfen nicht
über `/intern/activate` oder dessen Wiederaufnahme aktiviert werden.

Alle folgenden Aufrufe laufen ausschließlich über die bestehende mTLS-Schnittstelle.
Das Zertifikat bindet die Instanz. `session`, `job` und `version` benennen die
ursprüngliche Sitzung, den Auftrag und dessen beim Einlösen des Belegs gelieferte
Version. Diese Version bleibt für Wiederholungen aller Protokollschritte gleich.
Eine fremde Instanz, eine fremde Sitzung oder eine andere Version wird abgelehnt.
Die Anwendung muss ihre Websitzung, Feldrechte und Konfigurationsrevision vor jedem
lokalen Schreibschritt selbst erneut prüfen; das zentrale Protokoll ersetzt dies
nicht. Ein CLI-Auftrag darf keine Websitzung fingieren.

## Schritte

| Aufruf | Zusätzliche Eingaben | Dauerhafter Effekt |
| --- | --- | --- |
| `/intern/activation/prepare` | `previous`: bisherige Verbindungs-ID, bei erster Verbindung leer | Prüft Protokoll, Auftragsversion, Frist und bisherigen Zugang; reserviert den Slot. Beide Secrets bleiben erhalten. |
| `/intern/activation/status` | keine | Liest den gespeicherten Zustand ohne Tokenaustausch. |
| `/intern/activation/commit` | keine | Macht genau den vorbereiteten Kandidaten mit seiner festgelegten Generation nutzbar; der bisherige Zugang bleibt bis zur Laufzeitbestätigung nutzbar. |
| `/intern/activation/finalize` | `generation`: tatsächlich von der Laufzeit verwendete Generation | Sperrt den alten Zugang und entfernt danach dessen Secret und zentralen Token-Cache. Nur die passende, aktive Kandidatengeneration wird akzeptiert. |
| `/intern/activation/abort` | keine | Nur vor Commit zulässig. Sperrt den Kandidaten, entfernt dessen Secret und gibt den Slot frei. Nach Commit ist kein Abbruch mit Behauptung einer unveränderten Altverbindung erlaubt. |

Die Antworten enthalten `protocol`, `connection`, `generation`, `status`, keine
Tokenwerte. Zustände sind `prepared`, `committed`, `active` und `aborted`.
`committed` ist ausdrücklich noch keine Bestätigung einer aktiven lokalen Laufzeit.
Die lokalen Zustände des Gesamtplans (`validated`, `committing`, `needs_target`
usw.) müssen im noch anzuschließenden lokalen Journal abgebildet werden.

Eine vorbereitete oder committete Aktivierung blockiert konkurrierende Anmeldungen
und Protokoll-1-Aktivierungen desselben Slots. Andere Profile und Zwecke bleiben
unabhängig; die beiden möglichen Postfachanbieter teilen sich den Postfachslot.
Die Sperre wird auch im geschützten Speicherschritt geprüft. Der Ablauf legt keine
Kalendereinträge oder Aufgaben an und erteilt dafür keine Berechtigungen.

## Unterbrechungen und Wiederaufnahme

Jeder Schritt ist mit derselben Bindung wiederholbar. Nach einer unklaren Antwort
wird zuerst der Status gelesen. Ein vorbereiteter Auftrag wird nicht durch den
normalen Fristablauf entfernt: Die Anwendung könnte die lokale Konfiguration
bereits gespeichert haben. Eine Wiederaufnahme nach Neustart verwendet die
vorbereitete Generation. Ohne Nachweis des tatsächlich aktiven lokalen Adapters
darf `finalize` nicht aufgerufen werden.

Vor einem `abort` muss die Anwendung nachweisen, dass sie die neue Referenz noch
nicht dauerhaft übernommen hat. Bei unklarem lokalem Schreibergebnis muss sie
abgleichen und fortsetzen. Ein Abbruch ist kein Ersatz für diesen Abgleich.

Das Stilllegen des alten Zugangs wird vor der Secretlöschung gespeichert. Scheitert
die Löschung, vollendet ein wiederholtes `finalize` die Bereinigung. Ein nach dem
Commit getrenntes Konto oder eine veränderte Generation wird nicht wiederbelebt
und nicht als erfolgreich bestätigt. Eine reservierte, aber nicht mehr
fortsetzbare Aktivierung benötigt eine gezielte Wiederherstellung; keine
automatische Freigabe eines neuen konkurrierenden Auftrags.

## Zustandsformat und Kompatibilität

`auth-state.json` verwendet Schema 3 mit dem zusätzlichen, geheimnisfreien
`activations`-Journal. Es enthält Auftrags-ID, ursprüngliche Version, alten und
neuen Verbindungsbezug, Generation und Fortschritt. Schema 1 und 2 werden beim
Lesen migriert und erst beim nächsten Schreibzugriff als Schema 3 gespeichert.
Die Migration aktiviert keine bestehenden Aufträge. Inkonsistente oder fremde
Journalbezüge werden als beschädigter Zustand abgelehnt.

| Anwendung / Dienst | Vertrag |
| --- | --- |
| Bisherige Anwendung mit altem Dienst | Protokoll 1, bisheriger manueller Ablauf |
| Bisherige Anwendung mit erweitertem Dienst | Protokoll 1 bleibt verfügbar; dadurch noch keine unmittelbare lokale Aktivierung |
| Anwendung 9.0.1 mit erweitertem Dienst | Protokoll 2 nach ausdrücklicher Fähigkeitsprüfung, unmittelbare Aktivierung |
| Protokoll-2-Anwendung mit altem Dienst | Sicher ablehnen; kein Rückfall auf Protokoll 1 |

Ein späteres Update muss den erweiterten Dienst vor den auf Protokoll 2
umgestellten Anwendungswegen bereitstellen. Vorher sind Zustandsdatei und
verschlüsselter Geheimnisspeicher konsistent und getrennt vom Entschlüsselungsschlüssel
zu sichern. Ein alter Dienst kann Schema 3 nicht lesen. Seine Rückkehr erfordert
einen konsistenten kompatiblen Wiederherstellungsstand und einen Abgleich mit der
lokalen aktiven Konfiguration. Neue aktive Verbindungen dürfen dabei nicht durch
alte Referenzen ersetzt werden; widerrufene Tokens werden durch Wiederherstellung
nicht gültig. Es wurde mit dieser Entwicklungsarbeit kein Serverstand geändert.

## Bisherige Prüfung

Die ersten 13 Tests scheiterten vor der Erweiterung. Mit 9.0.1 decken die Auth-Tests auch
Statusabfrage, Wiederaufnahme (`/intern/job`, `/intern/recover`), wiederholte Belegeinlösung und den
Microsoft-Codetausch ab; die vollständige Prüfung erreicht 100 % Zeilen- und Branch-Abdeckung
([Release 9.0](Release-9.0.md)).
