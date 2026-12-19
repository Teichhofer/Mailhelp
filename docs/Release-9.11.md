# Mailhelp 9.11 – KI und Mailzusammenhänge

Lokale Umsetzung der [Planung 9.11](Planung-9.11.md) ab 19. Dezember 2026 auf Basis von 9.10.11
(`a1983ce2`, deployt ist 9.10.10). Jedes Arbeitspaket erhält einen eigenen Commit. Alle Prüfungen laufen lokal
unter Windows 11 (12 Threads, Python 3.12.10). Push und Deployment der Reihe 9.11 sind noch nicht
freigegeben. Der Commit-Hash eines Pakets wird mit dem folgenden Paket nachgetragen.

Prüfbefehle je Paket: `python -m devtools.check full --workers 12` (Paketbau, alle Python-Tests mit
100 % Zeilen- und Branch-Abdeckung, Lasttests), danach getrennt
`python -m pytest ui_tests -n 6 --dist worksteal --no-cov`; die Browserprüfung gilt nur mit Exit-Code 0
(auch die JavaScript-Abdeckung).

## AP 24 – Zusammengehörige Mailverläufe erkennen (9.11.0)

**Ausgangslage.** Mailhelp betrachtete jede Mail für sich. `mime.prepare` speicherte Message-ID,
In-Reply-To und References zwar in `mail.headers`, genutzt wurden sie nur für die Dublettenerkennung
(`processing/mail_duplicates.py`). Die Mailseite zeigte keine anderen Mails desselben Gesprächs; wer eine
Antwort las, musste die Ausgangsmail selbst suchen. Zitierte Passagen standen, soweit `mime.prepare` sie nicht
schon ab „Am … schrieb …:“ abgeschnitten hatte, mit `>` im Mailtext und wären bei einer Zusammenschau doppelt
erschienen – auch Text einer längst gelöschten Mail.

**Umsetzung.** `review/threads.py` verbindet Mails desselben Postfachs über die Kopfzeilen: Jede Mail nennt
höchstens 50 normalisierte Kennungen (Leerraum entfernt, Kleinschreibung, nur `<…@…>`), eine mehrfach
verwendete Message-ID gilt für ihre älteste Mail. Betreff (ohne „Re:“, „AW:“, „WG:“ …), Absenderadresse oder
-domain und Eingang höchstens 30 Tage nach der früheren Mail verbinden nur eine Antwort ganz ohne diese
Kopfzeilen und nur, wenn genau ein früheres Gespräch passt. Die Gruppen entstehen über eine Union-Find-Struktur;
die Reihenfolge folgt dem Eingang, sodass Verweise nichts umsortieren und keine Schleife bilden können.
Widersprüchliche Verweise (A antwortet auf B, B auf A) werden erkannt und auf der Seite benannt. Ein Verlauf
zeigt höchstens 50 Mails, die zeitlich nächsten, und nennt die Zahl der übrigen. `statements` liefert je Mail
die eigenen Absätze (ohne `>`-Zitate und ohne zitierte Nachricht unter „Am … schrieb …:“, „On … wrote:“ oder
„Ursprüngliche Nachricht“), jeden Absatz einmal und mit seiner Quellmail. Der Archivindex trägt dafür
`thread_ids`; `web/mail_threads.py` baut die Verläufe bei jeder Archivänderung neu und zeigt auf der Mailseite
die Karte **Mailverlauf**: je Eintrag Betreff als Link, Absender, Eingang, Grund („Antwort auf“, „Verweist
auf“, „Gleicher Betreff und Absender wie“ mit Link) und die eigenen Absätze. Zitate erscheinen nie: Sie
wiederholen eine Mail des Verlaufs oder stammen aus einer nicht (mehr) gespeicherten Mail. Kein Modellaufruf,
keine neue Zustandsdatei.

**Tests.** `tests/review/test_threads_911.py` (12 Tests), darunter
`test_acceptance_two_conversations_with_the_same_subject_stay_apart`,
`test_acceptance_a_reply_without_headers_joins_only_one_fitting_conversation` (kein Präfix, fremder
Absender, nach 30 Tagen, vor der Ausgangsmail, leere Adresse oder zwei passende Gespräche: keine Zuordnung) und
`test_acceptance_late_replies_missing_ids_and_cycles_give_a_bounded_traceable_thread` (Antwort nach 90 Tagen,
Mail ohne eigene Kennung, unbekannte Referenz, gegenseitige und Selbstverweise), außerdem Begrenzung auf 50 Mails,
keine Verläufe über Postfachgrenzen, Zitatentfernung und Absatzdubletten. `tests/web/test_mail_threads_911.py`
(6 Tests): Karte mit Links, Gründen und jedem Absatz genau einmal ohne KI-Aufruf; keine Karte ohne Gespräch;
`test_a_deleted_mail_leaves_the_thread_and_its_quoted_text_does_not_return` (auch eine Mail ohne Text bleibt
ohne Text); beschädigte Mail; anderes Postfach, Begrenzungs- und Widerspruchshinweis; Englisch. Browser:
`ui_tests/test_ui_mail_thread.py` (drei Mails als Verlauf, Link zur Ausgangsmail, Layout- und
Barrierefreiheitsprüfung auf Desktop, schmalem Telefon und iPhone).

**Ergebnis.** Python: 7.794 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf Lasttests
bestanden. Browser: 1.132 bestanden, 234 übersprungen, Exit 0.

**Grenzen.** Ohne Kopfzeilen erkennt Mailhelp nur Antworten mit Antwortpräfix; eine weitergeleitete Mail ohne
Kopfzeilen beginnt einen eigenen Verlauf. Eigene gesendete Mails liegen nicht im Bestand und fehlen daher im
Verlauf, auch wenn Antworten auf sie verweisen. Die Analyse der KI nutzt den Verlauf in 9.11.0 noch nicht.

**Rückkehr.** Auf 9.10.11 zurück ohne Datenänderung; die Karte entfällt, der zusätzliche Indexeintrag wird nur
im Speicher gehalten.
