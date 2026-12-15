from pathlib import Path

def edit(name, old, new):
    p=Path(name);s=p.read_text(encoding='utf-8');assert old in s,name;s=s.replace(old,new,1);p.write_text(s,encoding='utf-8')

edit('README.md','einschließlich der nachgeführten Betriebsanleitungen und Konfigurationsvorlagen.',
     'einschließlich der nachgeführten Betriebsanleitungen und Konfigurationsvorlagen.\nEinladungen funktionieren auch während der Ersteinrichtung; die Verwaltung bleibt\nBetreibern vorbehalten. Produktion, Demo und die Kundeninstanz `kunde` wurden am\n10. Dezember 2026 auf 9.6.1 aktualisiert.')
edit('CHANGELOG.md','- README, Serverhandbuch, Betriebsnachweis und Vorlagen werden mit den tatsächlich\n  bestätigten Deployment-Ergebnissen nachgeführt; geplante Schritte gelten nicht als Istzustand.',
     '- Produktion, Demo und `kunde` auf 9.6.1 aktualisiert; Host-Pakete aktualisiert und\n  den erforderlichen Neustart auf Kernel 7.0.0-48 durchgeführt. Landingpage abgeglichen,\n  Rückkehrsicherungen geprüft und Serverdokumentation samt Vorlagen synchronisiert.')
edit('docs/Version-9.6.md',
     'Stand: 9. Dezember 2026. Beschreibt die lokale Umsetzung; keine Aussage über einen\nbereits aktualisierten Produktionsserver. Quellstand und Prüfstatus stehen in der\n[Planung](Planung-9.6.md).',
     'Stand: 10. Dezember 2026. Version 9.6.1 ist auf Produktion, Demo und `kunde`\nbereitgestellt. Die Kundeninstanz befindet sich weiterhin in der Ersteinrichtung;\nPDF-Berichte stehen dort nach Abschluss der Einrichtung zur Verfügung.\nQuellstand und Prüfstatus: [Planung](Planung-9.6.md); Servernachweis: [Betrieb](Betrieb.md).')
edit('docs/Version-9.6.md',
     'Lokale Abnahme: 7254 Python-Tests und fünf Lasttests bestanden, 100 % Zeilen- und\nBranch-Abdeckung; 1045 Browserfälle bestanden und vollständige JavaScript-Abdeckung.\nEin Python-Test und 234 Browserkombinationen wurden übersprungen. Änderungen sind\nnoch nicht committed oder gepusht; es wurde kein Server aktualisiert.',
     'Erneute lokale Abnahme für 9.6.1: 7255 Python-Tests und fünf Lasttests bestanden,\n100 % Zeilen- und Branch-Abdeckung; 1045 Browserfälle bestanden und vollständige\nJavaScript-Abdeckung. Ein Python-Test und 234 Browserkombinationen übersprungen.\nDie zusätzliche Regression reproduziert die zuvor fehlenden Einladungsrouten\nin der Ersteinrichtung und prüft Kundenrechte, CSRF, Widerruf und Sitzungsentzug.')
edit('docs/Planung-9.6.md',
     '**Stand:** 9. Dezember 2026. **Status:** Lokal umgesetzt und vollständig geprüft, nicht deployt.',
     '**Stand:** 10. Dezember 2026. **Status:** Umgesetzt, vollständig geprüft und als 9.6.1 deployt.')
edit('docs/Planung-9.6.md',
     'Einlösung wird ein neuer Einladungslink benötigt. Es wurde kein Serverstand geändert.',
     'Einlösung wird ein neuer Einladungslink benötigt. Produktion, Demo und `kunde`\nlaufen auf 9.6.1; Einzelheiten und Rückkehr: [Betrieb](Betrieb.md).\n\nErneute Abnahme 9.6.1 einschließlich Regression der Einladungen in der Ersteinrichtung:\n7255 Python-Tests und fünf getrennte Lasttests bestanden, 100 % Zeilen- und Branch-\nAbdeckung. Anschließend 1045 Browserfälle bestanden, 234 übersprungen; vollständige\nJavaScript-Abdeckung. Docker-Smoke ohne Netzwerk mit synthetischen Einladungen,\nPDF-Erstellung, bytegenau eingebettetem Anhang und Sitzungsentzug erfolgreich.')
edit('docs/Planung-9.6.md',
     '- Änderungen sind lokal vorbereitet und noch nicht committed oder gepusht.\n  Keine Serverbereitstellung oder Synchronisierung einer Serverkopie vorgenommen.',
     '- Dies war die lokale Abnahme vor dem angeforderten Push und Deployment. Der\n  aktuelle 9.6.1-Stand mit erneuter Prüfung und Serverübernahme ist oben dokumentiert.')
edit('docs/Serverhandbuch.md',
     'Geprüft für Mailhelp 9.5.3 (Produktion), 9.5.0 (Demo, Kundeninstanz `kunde`); Anmeldedienst 9.3.8',
     'Geprüft für Mailhelp 9.6.1 (Produktion, Demo, Kundeninstanz `kunde`); Anmeldedienst 9.3.8')
edit('docs/Serverhandbuch.md','Stand: 4. Dezember 2026.', 'Stand: 10. Dezember 2026.')
edit('docs/Serverhandbuch.md','Compose 2.40.3, nginx 1.28.3. Stand 03.12.2026:',
     'Compose 2.40.3, nginx 1.28.3. Host-Pakete zuletzt am 10.12.2026 aktualisiert;\nNeustart auf Kernel `7.0.0-48-generic`, keine offene Neustartanforderung.\nSwap nach dem Neustart weiterhin aktiv. Stand 10.12.2026:')
edit('docs/Serverhandbuch.md','## Bestätigter Bestand und Grenzen',
     '## Bestätigter Bestand und Grenzen\n\nAktuell seit 10.12.2026: Produktion, Demo und `kunde` verwenden das geprüfte Image\n`mailhelp-production:9.6.1`. Der Quellstand liegt unter `/opt/mailhelp/releases/9.6.1`;\nGit-Revision und Dateiprüfsummen stehen im Servermanifest. Auth bleibt auf\n`inboxstride-auth:9.3.8-42162fe`. Die Landingpage ist unverändert aktuell\n(`/opt/inboxstride/releases/20261202T082959Z-42162fe`), inklusive deutscher und\nenglischer Rechtsseiten. Die folgenden älteren Versionsangaben sind Historie.\n\nRückkehr zur geprüften Version vor diesem Update: konsistente Sicherungen vom\n10.12.2026, 06:14:12 UTC, unter `/opt/mailhelp/backups/upgrade-9.6.1-20261210T061412Z`,\n`kunde-upgrade-9.6.1-20261210T061412Z` und `auth-host-maintenance-9.6.1-20261210T061412Z`.\nDie jeweilige `deployment.json` nennt vorherige Images und Archivprüfsummen.\nVorgehen und Ergebnisse: [Betrieb](Betrieb.md), Eintrag 10.12.2026.\n')
edit('docs/Serverhandbuch.md','Image `mailhelp-production:9.5.0-ddaf5a1` (wie Produktion und Demo)',
     'Image `mailhelp-production:9.6.1` (wie Produktion und Demo)')
edit('docs/Serverhandbuch.md','Release (seit 29.11.2026 `20261129T193535Z-988f55b`)',
     'Release (seit 02.12.2026 `20261202T082959Z-42162fe`)')
for name, old in [('production','9.5.3-worktree-1198d94d'),('demo','9.0.1-85352be'),('kunde','9.5.0-ddaf5a1')]:
    p=Path('ops/server/'+name+'.compose.example.yaml');s=p.read_text(encoding='utf-8').replace('mailhelp-production:'+old,'mailhelp-production:9.6.1').replace('/opt/mailhelp/releases/9.5.3-worktree-1198d94d','/opt/mailhelp/releases/9.6.1')
    lines=s.splitlines();lines[0]='# Verifizierter Stand 10.12.2026, Mailhelp 9.6.1; siehe Serverhandbuch und Betrieb.'
    if name=='production': lines[1]='# Git-Revision und Dateiprüfsummen: /opt/mailhelp/server-docs/MANIFEST.txt.'
    if name=='kunde': lines[1]='# Kundeninstanz seit 25.11.2026; Image und HTTPS am 10.12.2026 erneut geprüft.'
    p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
edit('ops/server/README.md',
     'Stand: 4. Dezember 2026. Produktion: Mailhelp 9.5.3,\n`mailhelp-production:9.5.3-worktree-1198d94d` (geprüfter, noch nicht committeter\nArbeitsstand auf Basis `0c5d4205`, Quellarchiv mit Dateiprüfsummenmanifest).\nDemo und `kunde`: `mailhelp-production:9.5.0-ddaf5a1`; zentraler Anmeldedienst:',
     'Stand: 10. Dezember 2026. Produktion, Demo und `kunde`: Mailhelp 9.6.1,\n`mailhelp-production:9.6.1`, Quellpfad `/opt/mailhelp/releases/9.6.1`.\nHost-Updates und erforderlicher Neustart auf Kernel 7.0.0-48 erfolgreich,\nSwap nach Boot aktiv; zentraler Anmeldedienst:')

edit('ops/server/swap.example.txt',
     'Zeile ergänzt. Generierte systemd-Unit geladen und aktiv, keine Bootprobe.',
     'Zeile ergänzt. Generierte systemd-Unit geladen und aktiv; nach kontrolliertem\nHost-Neustart am 10.12.2026 unter Kernel 7.0.0-48 weiterhin aktiv geprüft.')
