# Operation and updates <!-- mailhelp-id:betrieb/betrieb-und-update -->

Reviewed for Mailhelp 11.0.7 and sign-in service 9.10.10 on 30 Dec 2026.

## Version 11.0.7 with attachment text in the relevance check on 30 Dec 2026 <!-- mailhelp-id:betrieb/version-1107-mit-anhangstext-in-der-relevanz-am-30122026 -->

Production, demo and `kunde` switched from 11.0.5 to `mailhelp-production:11.0.7` at about 06:34 UTC
(commit `c0790e2e`). Auth, the landing release, configuration and prompt files stayed unchanged. All three state copies
passed, and both versions have the same analysis fingerprint. The services were stopped briefly for consistent backups.
Six host packages were updated (`cryptsetup`, `cryptsetup-bin`, `libcryptsetup12`, `libsqlite3-0`, `rsyslog`, `sudo`);
no restart is required. Ten HTTPS checks and all five production self-tests passed, and no container restarted
unexpectedly. Logs showed no warnings or errors up to 06:37 UTC. See
`/opt/mailhelp/uploads/deployment-1107-result.json`.
Each backup group keeps the 11.0.7, 11.0.5 and 11.0.3 sets; all 15 archives passed checksum and readability checks, and
the 11.0.1 sets were removed. To roll back, preserve current state, use the Compose files from
`11.0.7-20261230T063239Z`, start the 11.0.5 image and repeat the checks. State format and prompt files are the same.

## Version 11.0.5 with a shorter status page on 28 Dec 2026 <!-- mailhelp-id:betrieb/version-1105-mit-kuerzerer-statusseite-am-28122026 -->

Production, demo and `kunde` switched from 11.0.3 to `mailhelp-production:11.0.5` at about 15:51 UTC
(commit `ff66c03e`). Auth, the landing release, configuration and prompt files stayed unchanged. All three state copies
passed, and both versions have the same analysis fingerprint. The services were stopped briefly for consistent backups.
No host packages were pending and no restart is required. Ten HTTPS checks and all five production self-tests passed,
and no container restarted unexpectedly. Logs showed no warnings or errors up to 15:55 UTC. See
`/opt/mailhelp/uploads/deployment-1105-result.json`.
Each backup group keeps the 11.0.5, 11.0.3 and 11.0.1 sets; all 15 archives passed checksum and readability checks, and
the 10.0.0 sets were removed. To roll back, preserve current state, use the Compose files from
`11.0.5-20261228T155043Z`, start the 11.0.3 image and repeat the checks. State format and prompt files are the same.

## Version 11.0.3 with new AI models on 28 Dec 2026 <!-- mailhelp-id:betrieb/version-1103-mit-neuen-ki-modellen-am-28122026 -->

Production, demo and `kunde` switched from 11.0.1 to `mailhelp-production:11.0.3` at about 06:37 UTC
(commit `d56c6037`). Auth and the landing release stayed unchanged. All three state copies passed, and the services
were stopped briefly for consistent backups. No host packages were pending and no restart is required.
The new models change the analysis fingerprint, so the rollout script first confirmed that no mail was in progress.
**Failed first attempt:** the script aborted after stopping production because it also read files that are not mails.
Production was down for about one minute and was restarted unchanged on 11.0.1. The corrected script then succeeded.
Production's `prompts.yaml` and `decisions_prompts.yaml` were replaced with the templates from `d56c6037`; the previous
files are kept as `*.before-11.0.3`. Ten HTTPS checks and all five production self-tests passed, and no container
restarted unexpectedly. Logs showed no warnings or errors up to 06:41 UTC. No new mail had arrived by then, so the new
models had not yet been used on the server. See `/opt/mailhelp/uploads/deployment-1103-result.json`.
Each backup group keeps the 11.0.3, 11.0.1 and 10.0.0 sets; all 15 archives passed checksum and readability checks, and
the 9.12.4 sets were removed. To roll back, stop processing while no mail is in progress and preserve current state.
Restore both `*.before-11.0.3` files (owner 65532, mode 0600), because 11.0.1 rejects the new `prompts.yaml`. Use the
Compose files from `11.0.3-20261228T063409Z`, start the 11.0.1 image and repeat the checks.

## Version 11.0.1 with a new kernel on 26 Dec 2026 <!-- mailhelp-id:betrieb/version-1101-mit-kernelwechsel-am-26122026 -->

Production, demo and `kunde` switched from 10.0.0 to `mailhelp-production:11.0.1` at about 13:18 UTC
(commit `528d9793`). Auth and the landing release stayed unchanged. 11.0.0 was built but not deployed: a read-only
probe showed that it would have held back unfinished mail after the update; 11.0.1 fixes this. All three state copies
passed. The services were stopped for consistent backups. Host packages and the kernel were updated and the host was
restarted because of `libc6`; it now runs kernel 7.0.0-56. nginx, firewall, swap and backup timer are active and no
restart is pending. Ten HTTPS checks, invitation handling, PDF access control and all five production self-tests
passed. No container restarted unexpectedly. See `/opt/mailhelp/uploads/deployment-1101-result.json`.
Each backup group keeps the 11.0.1, 10.0.0 and 9.12.4 sets; all 15 archives passed checksum and readability checks,
and the 9.11.7 sets were removed. For rollback, stop processing and preserve current state. Verify
`11.0.1-20261226T131057Z` separately with 10.0.0 and reconcile later writes, decisions and access changes before
restoring Compose files and resuming processing. Repeat the checks.

## Version 10.0.0 on 21 Dec 2026 <!-- mailhelp-id:betrieb/version-1000-am-21122026 -->

Production, demo and `kunde` switched from 9.12.4 to `mailhelp-production:10.0.0` at about
06:53 UTC (commit `7d5c3b84`). Auth and the landing release stayed unchanged. After correcting
the demo directory in the offline check, all three state copies passed. The services were stopped
briefly for consistent backups. No host packages or reboot were pending. nginx 1.28.3 passed
configuration and live binary checks. Ten HTTPS checks, invitation handling, PDF access control
and all five production self-tests passed. No container restarted unexpectedly.
See `/opt/mailhelp/uploads/deployment-1000-result.json`. All 15 retained archives passed
checksum and readability checks. Each group retained the 10.0.0, 9.12.4 and 9.11.7 sets and
removed the 9.10.10 set. For rollback, stop processing and preserve current state. Verify
`10.0.0-20261221T065120Z` separately with 9.12.4 and reconcile later writes, decisions and
access changes before restoring Compose files and resuming processing. Repeat the checks.

## Server cleanup: old images, releases and single backups (21 Dec 2026) <!-- mailhelp-id:betrieb/serverbereinigung-alte-images-releases-und-einzelsicherungen-21122026 -->

With the operator's approval, old Mailhelp images (9.2.1 to 9.9.9), old sign-in service images, the build cache,
release directories other than 9.12.4, 9.11.7 and 9.10.10, old landing releases and source archives, and single
backups outside the retention rule were removed after a dry run. Free disk space rose from 1.9 GB (90 %) to 10 GB
(46 %). The system journal is now limited to 200 MB. Running versions, the rollback points 9.11.7 and 9.10.10,
the three update backups per target and the daily Dropbox backup were kept; all services stayed healthy. The
[German record](../Betrieb.md) has the details.

## Version 9.12.4 with new production prompts and host update (20 Dec 2026) <!-- mailhelp-id:betrieb/version-9124-mit-neuen-produktionsprompts-und-host-update-20122026 -->

At about 09:36 UTC production, demo and `kunde` switched to `mailhelp-production:9.12.4` (commit `da6ad3cf`,
pushed with the whole 9.12 series); the sign-in service stayed on `inboxstride-auth:9.10.10-2649cab`.
Before the switch the candidate read copies of all stored states of the three instances; all were
readable, and the production configuration passed `--check` with the new prompt file. No host packages were
pending and no reboot is needed. Production's `runtime/prompts.yaml` was replaced with the current version, so
the prompt templates approved in 9.11.7 now apply there too; the previous file is kept as
`prompts.yaml.before-9.12.4`, and `decisions_prompts.yaml` is unchanged. All ten HTTPS checks passed, no
container restarted, and production's self-test passed all five checks. The landing page was already up to
date. To roll back use the verified backups ending in 9.12.4-20261220T093628Z; 9.11.7 cannot read proposals
that already store reminders or subtasks. The [German record](../Betrieb.md) has the details.

## Version 9.11.7 with host update and landing page (19 Dec 2026) <!-- mailhelp-id:betrieb/version-9117-mit-host-update-und-landingpage-19122026 -->

At 16:52 UTC production, demo and `kunde` switched to `mailhelp-production:9.11.7` (commit `d1ae72ca`,
pushed with the whole 9.11 series); the sign-in service stayed on `inboxstride-auth:9.10.10-2649cab`.
Before the switch the candidate read copies of all stored states of the three instances; all were
readable. No host packages were pending and no reboot is needed. All ten HTTPS checks passed, no
container restarted, and production's self-test passed all five checks. The landing release
`20261219T165512Z-d1ae72c` publishes the updated privacy pages. Production still reads its own
`runtime/prompts.yaml`, so the prompt templates approved in 9.11.7 apply only to `kunde` and the demo for
now. To roll back use the verified backups ending in 9.11.7-20261219T165059Z; the
[German record](../Betrieb.md) has the details.

## Version 9.10.10 with sign-in service and host update (19 Dec 2026) <!-- mailhelp-id:betrieb/version-91010-mit-anmeldedienst-und-host-update-19122026 -->

At 06:03 UTC production, demo and `kunde` switched to `mailhelp-production:9.10.10` (commit `2649cabb`,
pushed), the sign-in service to `inboxstride-auth:9.10.10-2649cab`. Before the switch the candidate read
all stored states of the three instances read-only with the self-test's check; all were readable. The
host update installed seven packages (curl, Perl) and needs no reboot. All ten HTTPS checks passed, no
container restarted, and production's self-test passed all five checks. The landing page was current.
To roll back use the verified backups ending in 9.10.10-20261219T060040Z and set
`AUTH_IMAGE_TAG=9.9.9-0d0bf0e`; the [German record](../Betrieb.md) has the details.

## Version 9.9.9 with sign-in service and host update (18 Dec 2026) <!-- mailhelp-id:betrieb/version-999-mit-anmeldedienst-und-host-update-18122026 -->

At 19:01 UTC production, demo and `kunde` switched to `mailhelp-production:9.9.9` (commit `0d0bf0e9`,
pushed), the sign-in service to `inboxstride-auth:9.9.9-0d0bf0e`. Before the switch the candidate read
all stored states of the three instances read-only with the self-test's check; all were readable. The
host had no pending packages and needs no reboot. All ten HTTPS checks passed, no container restarted,
and production's self-test passed all five checks. The landing page was current. To roll back use the
verified backups ending in 9.9.9-20261218T185912Z and set `AUTH_IMAGE_TAG=9.3.8-42162fe`; the
[German record](../Betrieb.md) has the details.

## Batch retry in 9.8.13 (18 Dec 2026) <!-- mailhelp-id:betrieb/sammelwiederholung-in-9813-18122026 -->

At 06:34 UTC production, demo and `kunde` switched to 9.8.13. The confirmation
page included all 27 failed emails. No retry was submitted. Ten HTTPS checks
passed. The host updated libgstreamer1.0-0 and required no reboot. To roll back
to 9.8.12 use the verified Compose backups ending in 9.8.13-20261218T063309Z
after checking for newer commands and completed actions.

## Google sign-in during calendar selection (17 Dec 2026) <!-- mailhelp-id:betrieb/google-anmeldung-bei-der-kalenderwahl-17122026 -->

At 10:03 UTC production, demo and `kunde` switched to 9.8.12. All ten HTTPS checks
passed. No host updates or reboot were pending. The calendar page returned 200
with a prompt to renew the Google grant. The user must sign in to load calendars.
For rollback to 9.8.11 use the verified backups ending in 9.8.12-20261217T100207Z
after checking for newer changes.

## Version 9.8.11 and host update (17 Dec 2026) <!-- mailhelp-id:betrieb/version-9811-und-host-update-17122026 -->

Production, demo and `kunde` switched from 9.8.9 to 9.8.11 at 09:36 UTC
using the tested working tree based on 951b8e5f. All ten HTTPS checks passed.
Fourteen host packages were updated. nginx passed validation and no reboot was
required. The landing site and auth service stayed unchanged. Calendar selection
is pending. IServ reported a DNS failure before and after the switch. For rollback
use the verified Compose backups ending in 9.8.11-20261217T093437Z after checking
for newer state changes. See the German operations log for the full procedure.

## Production calendar draft (17 Dec 2026) <!-- mailhelp-id:betrieb/kalenderentwurf-in-produktion-17122026 -->

Two requests to `/einstellungen/zielprofile` failed with HTTP 500 at 06:58 CET.
The draft still referenced the configuration from before the two report limits
changed on 3 December. We verified the original SHA-256 and the independent changes,
saved the draft under `/opt/mailhelp/backups/profile-repair-20261217T060442Z/`,
and briefly paused the production container to atomically update the base hash
and increment the draft version from 7 to 8. The active configuration and pending
values stayed unchanged. No release or calendar write took place. The renderer
returned 200 with a synthetic session and stubbed diagnostics and mail counts.
Unauthenticated HTTPS returned 303. Restore the original file under the same pause
only if no subsequent edits exist. Restoring it also restores the conflict.

## Version 9.8.9 and host update (16 Dec 2026) <!-- mailhelp-id:betrieb/version-989-und-host-update-16122026 -->

Production, demo and `kunde` switched from 9.8.7 to 9.8.9 (commit `de06eee1`).
Auth stayed on 9.3.8. Every signed-in page now shows the problems that need
action at the top. Offline checks covered these notices as well. All ten HTTPS
checks returned 200 and mail retrieval resumed. Google Calendar still needs a
target calendar; this is now shown on every page. Initial setup and operator
access remain pending for `kunde`. The host received three package upgrades
(dpkg, sudo, patch). The nginx configuration and running binary passed
inspection. No reboot was required. The landing pages matched Git.

All 15 archives retained for 9.8.9, 9.8.7 and 9.8.5 passed verification.
To roll back, preserve current data, reconcile pending writes and restore the
Compose files from the 9.8.9 backups dated 20261216T115100Z. Validate each
configuration, start the existing 9.8.7 image and repeat the HTTPS checks.
The [German operations log](../Betrieb.md) records the exact paths and versions.

## Version 9.8.7 and host update (15 Dec 2026) <!-- mailhelp-id:betrieb/version-987-und-host-update-15122026 -->

Production, demo and `kunde` switched from 9.8.5 to 9.8.7 (commit `e8a85760`).
Auth stayed on 9.3.8. Offline checks covered the corrected OpenRouter event
schema. The deployment did not replay the 25 earlier failures. All ten HTTPS
checks returned 200 and mail retrieval resumed. Google Calendar still needs a
target calendar. Initial setup and operator access remain pending for `kunde`.
The host had no outstanding package upgrades. The nginx configuration and
running binary passed inspection. No reboot was required. The landing pages
matched Git. A separate GitHub Pages run could not locate its uploaded artifact.

All 15 archives retained for 9.8.7, 9.8.5 and 9.7.1 passed verification.
To roll back, preserve current data, reconcile pending writes and restore the
Compose files from the 9.8.7 backups dated 20261215T103329Z. Validate each
configuration, start the existing 9.8.5 image and repeat the HTTPS checks.
The [German operations log](../Betrieb.md) records the exact paths and versions.

## Version 9.8.5 and host update (15 Dec 2026) <!-- mailhelp-id:betrieb/version-985-und-host-update-15122026 -->

At the user's explicit request, 9.8.5 was pushed. Production, demo and `kunde`
then moved from 9.7.1 to `mailhelp-production:9.8.5`. Auth stayed on
`inboxstride-auth:9.3.8-42162fe`, because its 9.8 change only affects Windows.
The image passed version, help, offline configuration and synthetic smoke
checks before the switch. All ten HTTPS checks returned 200. Mail retrieval
resumed and the host received 11 package upgrades, including nginx. The nginx
configuration and running binary passed inspection. No reboot was required.
The landing pages matched Git. The production calendar still needs a target
selection. Customer setup and operator access remain open.

For rollback, stop processing and preserve current receipts. Restore the
Compose files for 9.7.1 from the 20261215T061026Z backup sets, validate
the configuration and restart the services. No compatibility step is needed
because no stored format changed. The [German record](../Betrieb.md) lists
paths, hashes, package versions and the backup retention results.

## Version 9.7.1 and host update (13 Dec 2026) <!-- mailhelp-id:betrieb/version-971-und-host-update-13122026 -->

Production, demo and `kunde` moved from 9.6.1 to `mailhelp-production:9.7.1`.
Auth stayed on `inboxstride-auth:9.3.8-42162fe`. All four HTTPS health checks
passed. The host received 13 package upgrades. The nginx configuration and
running binary passed inspection. No reboot was required. The published
landing pages matched Git. The production calendar still needs a target
selection. Customer setup and operator access remain open, while both
online operator checks passed. No trial instances were present.

For rollback, stop processing and preserve current receipts. Restore the
Compose files for 9.6.1 from the 20261213T060006Z backup sets, validate
the configuration and restart the services. Reconcile pending writes before
retrying. The [German record](../Betrieb.md) lists the exact paths, host
package versions, verification steps and backup retention results.

## Version 9.6.1 and host update (10 Dec 2026) <!-- mailhelp-id:betrieb/version-961-und-host-update-10122026 -->

At the user's explicit request, production, demo and `kunde` were updated to
`mailhelp-production:9.6.1`. Sources: `/opt/mailhelp/releases/9.6.1`; final Git
revision and file hashes: `/opt/mailhelp/server-docs/MANIFEST.txt`. Auth remains
on `inboxstride-auth:9.3.8-42162fe`. The [German record](../Betrieb.md) is the detailed
operational record, including archive hashes, commands and rollback instructions.

Full local acceptance: 7255 Python tests passed, one skipped, 100% line and branch
coverage, then five separate load tests passed. The browser suite ran afterwards
with six workers: 1045 passed, 234 expected skips, full JavaScript coverage.
Ruff, mypy, wheel/source builds and help validation passed. An isolated Docker
smoke used synthetic invitations and a PDF with its byte-exact original attachment;
customer roles, CSRF, replay, restart and session revocation were checked.

Consistent rollback sets were created with all four containers stopped at
06:14:12 UTC: `upgrade-9.6.1-20261210T061412Z`,
`kunde-upgrade-9.6.1-20261210T061412Z` and
`auth-host-maintenance-9.6.1-20261210T061412Z` below `/opt/mailhelp/backups`.
Private secrets remain separate from the documentation. Previous application
images remain available: production 9.5.3-worktree-1198d94d, demo/customer 9.5.0-ddaf5a1.

Host packages were updated with apt update/upgrade, including phased updates;
seven packages upgraded and none remaining. A pre-existing reboot request was
resolved by a controlled reboot to kernel 7.0.0-48-generic. Swap remained active,
nginx 1.28.3 passed configuration and running-binary checks, Docker 29.1.3 and
Compose 2.40.3 were verified. Certbot v5.10.0 was pulled again. No reboot remains
required. The paused daily backup timer was enabled again after maintenance.

All application/auth HTTPS health endpoints returned 200, login/invitation
pages and static JavaScript were checked, and the production PDF route requires
a session. `kunde` remains in initial setup; reports become available after setup.
The landing release compare returned LANDING_AKTUELL, including unchanged legal
pages; release 20261202T082959Z-42162fe remains active. All three applications run
9.6.1 without OOM or Docker restarts. The trial image template was updated.

### Retention, rollback and verification <!-- mailhelp-id:betrieb/version-961-und-host-update-10122026-2 -->

Retention was applied after successful verification: production/demo and customer
retain 9.4.0, 9.5.0 and 9.6.1 update sets; Auth retains 9.3.1, 9.3.8 and the new
complete host-maintenance set. Only older matching sets and exclusively associated
metadata were deleted after path and archive checks. Special backups, releases,
images, daily backups and unchanged landing backups remain intact. Exact IDs are
recorded in `/opt/mailhelp/uploads/retention-961.json`.

Rollback restores the backed-up Compose files and previous images while keeping
current action/idempotency data. Do not blindly restore old runtime data; use the
handbook's consistent data recovery procedure only when required. An application
rollback does not downgrade host packages or the kernel. Handbook, operational
record and templates were committed and mirrored without secrets to server-docs,
which remains included in daily Dropbox backups.

Failed preliminary attempts are separate from the verified state: a source/hash
mismatch stopped before build or runtime changes. The first rollout exposed a
404 invitation route in unfinished customer setup. A regression test failed before
the fix; initial-setup routes and explicit operator checks were added, followed by
full acceptance and a verified corrected rollout. No real invitations were sent
and no calendar/task writes were performed by deployment checks.

The first repeated browser run had one existing chart-tooltip hover failure
(1044 passed, 234 skipped). The identical targeted desktop case passed without
changes. A second full run encountered Chromium ERR_NO_BUFFER_SPACE while
loading a help-chat file; that mobile case also passed unchanged in a targeted
rerun. Host memory was sufficient and other users' browsers were left untouched.
The final complete rerun passed with 1045 cases and full JavaScript coverage.
No check was disabled or weakened and no application changes were made for these
isolated failures.

## Swap buffer installed and report resumed (4 Dec 2026) <!-- mailhelp-id:betrieb/swap-puffer-eingerichtet-und-bericht-fortgesetzt-04122026 -->

The user explicitly approved the prepared 1 GiB swap buffer. The 04:39 UTC
precheck found 1805 MiB RAM, no swap and 5.3 GiB free disk space. The report
remained paused at 1923 emails and 1812 calls. Production still used
`mailhelp-production:9.5.3-worktree-1198d94d`, started at 02:31:03 UTC with
RestartCount 0. No application release or deployment was performed.

At 04:40 UTC, the original fstab was backed up with its permissions to
`/opt/mailhelp/backups/swap-20261204T044020Z/fstab.before`; `setup.json` records
paths, size, approval and before/after hashes. A regular 1073741824-byte file
at `/swapfile-mailhelp` was created as root/0600, initialized and enabled.
Exactly one `/swapfile-mailhelp none swap sw 0 0` entry was added atomically
to the existing fstab. Verification before and after replacement found no
parse/validation errors; the regular-file warning is expected for a swap file.
After `systemctl daemon-reload`, the generated swap unit is loaded and active.
The host reports 1023 MiB usable swap (a 1 GiB file), with 4.3 GiB disk space free.

The report resumed at 04:41 UTC through valid HTTPS session, CSRF, version and
idempotency checks, preserving progress: status `running`, version 6. HTTPS
health passed. At 04:41:52 UTC it remained running with 1813 calls; swap use was
765 MiB, available RAM about 859 MiB, with no additional container start. The
buffer is being used. This does not claim that high application memory use is
fixed. No reboot test was performed; fstab validation and the active generated
systemd unit confirm the persistent setup.

At 04:44:48 UTC, the report had advanced to 1957 emails and 1845 calls, still
running, with about 501 MiB swap used and 520 MiB RAM available. No Docker OOM
event occurred after setup; RestartCount remained 0. Results and consumed calls
were preserved.

Rollback: compare swap use with available RAM, stopping consumers safely if
needed before disabling swap. After successful `swapoff`, verify inactivity,
remove only the added fstab entry or restore the backup without overwriting
later changes, validate and reload systemd. Remove only the verified regular
inactive swap file. Check services, HTTPS and authenticated report resumption.
The handbook and secret-free template were updated; the server documentation
copy remains included in daily backup. No commit/push has been requested.
Documentation/help-resource checks passed. An additional localization inventory
check found a stale key in the concurrently present report-table change; that
separate finding is unrelated to swap setup and remains open.

## Memory exhaustion after the budget update (3 Dec 2026) <!-- mailhelp-id:betrieb/speichermangel-nach-dem-budgetupdate-03122026 -->

The later final check found the report paused with the normal restart message,
1923 emails read and 1812 calls consumed, below its effective 5472-call budget.
Docker records an OOM at 21:11:03 UTC, exit 137 and automatic restart at 21:11:04
UTC (RestartCount 1). Kernel records checked in an explicit UTC window confirm
global memory exhaustion and termination of Mailhelp with roughly 1 GiB RSS.
There was no preceding application error record.

The host has about 1805 MiB RAM, no swap and 4.8 GiB free on the root filesystem.
After restart, production used about 371 MiB, demo 87 MiB, `kunde` 82 MiB and
auth 39 MiB. Report progress and call counters were preserved; version 9.5.3 and
the new budget remain active. HTTPS health is reachable. The report remains
paused pending mitigation. The earlier 1904-email observation was the successful
initial check before this OOM, not evidence of a stable resumed run.

A reversible 1 GiB swap buffer (root/0600, one fstab entry) is prepared in
`ops/server/swap.example.txt`, including backup, validation and rollback steps.
Automatic approval review rejected execution because this additional persistent
host change was not explicitly authorized by the user. The rejected command did
not run: no swap file or fstab change was made at that time. The later explicit
approval and installation on 4 December are documented in the current record above.
No memory fix is claimed and the report is not repeatedly resumed without a
mitigation. Swap would buffer peaks; investigating application memory use is
a separate task.

## AI call budget for activity reports (3 Dec 2026) <!-- mailhelp-id:betrieb/ki-aufrufbudget-fuer-taetigkeitsberichte-03122026 -->

Production was switched at 21:08 UTC to `mailhelp-production:9.5.3-worktree-1198d94d`.
This is a tested, uncommitted working tree based on `0c5d4205`, identified by the
source archive SHA-256 `1198d94df6589c75b6835b7989b066c439aceb93338acb38592ccbccadd35481`
and the adjacent file-digest manifest in `/opt/mailhelp/uploads`. All 765 extracted
source files were verified. The earlier preliminary image `9.5.3-worktree-d57fbbf5`
was tested offline only and never activated.

Production retains `max_mails: 5000`; only `activity_report.max_llm_calls` was
changed from 3000 to 7500. The effective budget is the lower of the configured
ceiling, 7500, and 1.5 times the listed emails within the mail limit, rounded down.
Relevance, event extraction, repairs and requested extractions share the budget.
Resume and restart preserve consumed calls. The running image confirmed a budget
of 5472 calls for the existing 3648-email report.

Validation: 121 targeted report/Web tests passed. The full Python check with 12
workers passed 7216 tests with one platform skip and 100% line and branch coverage
(46466 statements, 12998 branches). Five documentation/inventory failures from the
initial run were corrected. A subsequent isolated latency check measured 511 ms
against a 500 ms limit; rerunning all four load-test files passed all five tests,
with a 448 ms median for that case. Ruff and Mypy (464 source files) passed.

The full browser run used six workers separately from Python: 1022 passed and 234
expected skips; twelve cases initially lacked WebKit and two encountered resource/
hover failures. After installing WebKit, all 14 affected cases passed with `--lf`.
The unchanged harness verified 100% block coverage of all ten scripts from the
full run's six worker records. No tests or coverage regions were excluded.
Dedicated temporary/cache paths addressed the Windows temp-directory access error.

Required host update commands succeeded; no packages were upgraded, and the three
libdrm packages remain deferred by Ubuntu phasing, with no manual holds. nginx
1.28.3 passed configuration/service/running-binary checks; no reboot is required.
Docker 29.1.3 and Compose 2.40.3 remain installed. Python and certbot helper images
were checked/pulled. The landing release comparison found no differences.

Only production was stopped. Compose and the complete runtime were backed up
consistently under `/opt/mailhelp/backups/production-report-budget-9.5.3-20261203T210811Z`;
gzip integrity and tar structure passed. Configuration was replaced atomically
with original permissions, validated offline, and Compose image/build context
updated. Production was started without building dependencies. HTTPS health is
`ok`; the report resumed through valid session, CSRF, version and idempotency
checks at 1899 emails read. It then advanced to 1904 emails and 1795 calls with
status `running`. Demo, customer instance and auth were unchanged.

Rollback: stop production, restore the saved `production-compose.yaml`, set the
call ceiling back to 3000, validate and start 9.5.0. Restore the complete saved
configuration only if later settings will not be overwritten. Preserve current
JSON state; resume through the authenticated report action where applicable.

The handbook, DE/EN operating record and affected templates were synchronized to
`/opt/mailhelp/server-docs`: 31 files transferred, all 40 file digests verified,
production Compose template validated and backup inclusion confirmed.
No commit/push has been requested; neither the archive nor server
documentation copy replaces the outstanding Git backup.

## Production report limit raised to 5000 emails (3 Dec 2026) <!-- mailhelp-id:betrieb/produktionsgrenze-fuer-taetigkeitsberichte-auf-5000-mails-erhoeht-03122026 -->

At the user's request, `activity_report.max_mails` in
`/opt/mailhelp/runtime/config.yaml` was changed from 2000 to 5000. At this stage,
the separate `max_llm_calls` limit remained 3000. Production continued to run
Mailhelp 9.5.0, image `mailhelp-production:9.5.0-ddaf5a1`; demo and customer
instances were unchanged. The configuration was backed up with its original
permissions at `config.yaml.before-report-5000-20261203T193314Z`, changed atomically,
and validated using the Settings model before restarting only the production container.

The running report paused normally with 688 emails read. It was resumed through
the regular HTTPS login and report action, checking session, CSRF, version and
idempotency key. A previous loopback login attempt with a different Host header
failed with HTTP 403; the HTTPS login succeeded without disabling any checks.
Subsequent checks confirmed 712 emails read, 663 AI calls, continued processing
and HTTPS health `ok`.

Rollback: change only `activity_report.max_mails` back to 2000, validate, restart
production and resume through the authenticated report action where applicable.
Do not reset report progress. Restore the entire private configuration backup
only if no later configuration changes need preserving.

The German server handbook and secret-free template were synchronized to
`/opt/mailhelp/server-docs`; 37 checksums were verified and the active backup
configuration still includes that path. These documentation changes remain
uncommitted until an explicit commit/push request.

Historical verified server update on 19 November 2026: production and demo ran Mailhelp
7.9.3 from commit `70f671b04b84b91c2ddaab4b2a63b4a567aabbb7` using image
`mailhelp-production:7.9.3-70f671b`. Production configuration, credentials, sessions
and action receipts were preserved; public HTTPS, both demo languages, demo network
isolation and Google access were verified. At that point the central OAuth service was not enabled.
The later verified inventory and current limits are recorded in the
[server handbook](../Serverhandbuch.md); this historical entry does not supersede it.
See the [German operating record](../Betrieb.md) and [server templates](../../ops/server/README.md)
for exact paths, consistent backups, update order and rollback restrictions. Never
overwrite newer action receipts with a pre-update runtime backup.

Server changes also follow the documentation requirement in [AGENTS.md](../../AGENTS.md).
Once setup, a change or a repair has been verified as successful, update the confirmed
state, reproducible steps, affected versions, checks and rollback procedure before
reporting the work complete. This includes DNS, nginx, TLS, containers, systemd,
firewall rules, file permissions, backups and OAuth configuration. Clearly label
failed or reverted attempts rather than describing them as the active setup.
Keep secrets outside Git.

[The server handbook](../Serverhandbuch.md) and secret-free templates under `ops/server/`
combine the verified inventory with rebuild and recovery instructions. Documented
instructions do not prove a recovery drill; this document retains historical
operational evidence. Local notes and
server-only configuration files do not replace a Git-backed source of truth.

## Recurring processing errors <!-- mailhelp-id:betrieb/wiederkehrende-verarbeitungsfehler -->

For one paused date/time clarification fixed in 8.1: stop the application and make
a consistent private backup. Check the mail ID, proposal ID, current version,
answered question and stored normalized answer, including an unambiguous four-digit
year. Run `python -m devtools.recover_revision --data data/production --mail <mail-id> --proposal <proposal-id> --version <version> --timezone Europe/Berlin`
using the actual data path and configured timezone. The default is read-only preflight.
Only after successful preflight, repeat with `--apply`. The tool rechecks version and
state under lock and requeues just this answer without a model call or external action.
Restart and verify exactly one successor version, the correct local start and the
remaining end question. Never reset all paused answers. On failure keep it paused;
restore the consistent backup only while stopped and before new processing, without
overwriting newer write evidence. Ask the user for the missing end; never guess it.

Mailhelp tries the same failure for an email at most five times. The intervals are 1 minute, 5 minutes, 30 minutes and 2 hours. After that, the email remains stored and is no longer picked up automatically. Permanent errors are abandoned immediately. Provider rate limits apply only their own waiting period. Status shows the stage, start, attempt count and next attempt. Telegram reports abandonment once, with a link to the email if the web interface is enabled.

`logging.verbose: false` reduces routine lines: unchanged folder counts hourly, one completion per Telegram poll, and web requests only on errors or when taking over a second. The first stack trace stays complete; repeats appear every 15 minutes with a counter. “Verbose log” enables individual messages after a restart; full LLM contents still require their own switches. The synthetic daily limit is 2 MB with unchanged rotation limits.

New state files contain optional retry fields. Before returning to an older version, these must be removed compatibly from the current state. Never blindly replace later confirmed write outcomes with an old backup.

## Starting, checking and stopping <!-- mailhelp-id:betrieb/starten-pruefen-beenden -->

| Command or page | Effect |
| --- | --- |
| `mailhelp --check --config-directory .` | Validates configuration without network access |
| `mailhelp --check-access --config-directory .` | Checks all access without writing |
| `mailhelp --config-directory .` | Starts the service |
| **Settings → Restart Mailhelp** | Controlled restart; saved changes take effect |
| **Settings → Stop Mailhelp** | Stops the service |

Only one instance runs per data directory. **Reload configuration** changes connections without restarting the process.

## Saving, activating, reloading and restarting <!-- mailhelp-id:betrieb/speichern-aktivieren-neuladen-und-neustart -->

| Step | What happens | When it takes effect |
| --- | --- | --- |
| Save | After the preview (“Review”), a changed setting is written to `config.yaml`. The page says “saved” until it takes effect. | – |
| Apply during operation | Mailhelp automatically applies settings such as polling intervals, retention, metrics, personal information, notifications, event durations, proposal matching, drafts and briefings. | At the next safe point, without a restart |
| Activate | Mailboxes, IServ accounts and target profiles are saved as drafts on their pages and activated only after another explicit confirmation (**Apply draft**, **Check connection and activate mailbox**). | Between two mailbox cycles |
| Reload configuration | **Explicitly reload configuration** applies topics, prompts, mailboxes, credentials and target profiles after unfinished analyses are complete. | At the next safe point, without restarting the process |
| Restart | **Restart Mailhelp** shuts down the service cleanly and starts it again; all other saved settings, web access and data-directory changes take effect. | Immediately after the restart |

Saving or activating never creates tasks or events; that always requires explicit confirmation of a proposal.

## Demo instance <!-- mailhelp-id:betrieb/demo-instanz -->

`mailhelp --demo --config-directory <leeres Verzeichnis>` starts a demo with 30 prepared sample emails, without a mailbox, Telegram, AI or real targets. Each visitor gets a private copy for two hours through “Start demo”; confirmations are simulated only. Port and hostnames: `MAILHELP_DEMO_PORT`, `MAILHELP_DEMO_HOST`, `MAILHELP_DEMO_ALLOWED_HOSTS`. The demo refuses directories belonging to normal installations, and vice versa.

Starts are limited to 5 per client and 60 overall per hour. Behind your own reverse proxy, set `MAILHELP_DEMO_TRUST_PROXY=1` so the client address comes from `X-Forwarded-For` (last entry; the proxy must append its peer address, as nginx, Caddy and Traefik do). Do not set the variable without a proxy, or visitors could bypass the limit with an invented header. Visitors answer clarification questions only with prepared example answers and reset their own copy through “Restart demo”. The demo automatically removes expired copies.

Since 8.8.5 the demo shows the customer interface (customer navigation, settings overview with info cards for areas only an own instance offers). Only customer routes without account, settings, messaging and AI functions are reachable; everything else answers 403 “Not available in the demo”, including `/status`, `/abgleich` and `/auswertung`. Smoke checks after a deployment therefore check `/`, `/offen`, `/verbrauch` and `/einstellungen` of a started demo. The first start of 8.8.5 ends existing visitor sessions once (they had no role yet); visitors start the demo again.

### Demo in a Docker container <!-- mailhelp-id:betrieb/demo-im-docker-container -->

```sh
MAILHELP_DEMO_ALLOWED_HOSTS=demo.example.org docker compose -f compose.demo.yaml up -d --build
```

`compose.demo.yaml` starts the same image entry point with `--demo` and a separate `demo-daten` volume. It does not mount the normal instance’s `.env`, `config.yaml`, data or logs. Both instances run independently, including simultaneously. The `mailhelp-demo` network is internal, so the container cannot reach the internet. This is the second protective layer: the demo does not construct clients for mailboxes, Telegram, AI or targets in the first place.

The HTTPS proxy for the demo subdomain joins `mailhelp-demo` and forwards to `mailhelp-demo:8765`. An internal network cannot publish a port on the host. If the proxy runs on the host (for example Tailscale Serve), the service needs a normal network with `127.0.0.1:<Port>:8765`; a firewall rule for the demo network then blocks outbound traffic (on Linux in the `DOCKER-USER` chain). Keep `MAILHELP_DEMO_TRUST_PROXY` set only while the proxy is the container’s sole point of access.

To reset the entire demo, stop its container and delete the `demo-daten` volume. At the next startup the directory is empty and receives a new marker.

### Language entry points behind the proxy (verified on 18 Nov 2026 with 7.8.1) <!-- mailhelp-id:betrieb/sprach-einstiege-hinter-dem-proxy-verifiziert-am-18112026-mit-781 -->

Since 7.8.1, Mailhelp serves `/de/`, `/en/` and `/sprache?wert=de|en` itself. The answer is a redirect (303) to the start page with the cookie `mailhelp_lang` (`Secure`, `SameSite=Lax`, one year); an invalid value returns 400. The proxy therefore passes these paths through unchanged and sets neither a language cookie nor a redirect of its own.

Switching an existing proxy configuration:

1. Check at the container without the proxy that `/en/` answers 303 with `Set-Cookie: mailhelp_lang=en`.
2. Back up the configuration file of the demo subdomain.
3. Remove the mappings for the language cookie and the cache header, the two `add_header` lines for them and the blocks `location = /de/` and `location = /en/`.
4. Run `nginx -t` and only on success `systemctl reload nginx`; otherwise restore the backup.
5. Check over HTTPS: `/en/` with a German browser shows the English start page, `/de/` with an English browser the German one; a demo start shows the matching sample data.

Way back: copy the backed-up file back, `nginx -t`, `systemctl reload nginx`. Versions before 7.8.1 need the proxy redirect because they do not know `/de/` and `/en/`.

### Server update with an image (verified on 18 Nov 2026, 7.7.6 → 7.8.1) <!-- mailhelp-id:betrieb/server-update-mit-image-verifiziert-am-18112026-776-781 -->

The productive instance and the demo run as Compose projects of the same image. The update ran as follows:

1. Create a source archive of one commit: `git archive <commit> Dockerfile README.md pyproject.toml requirements.lock src`; on the server, unpack it into its own release directory `<version>-<commit>` and build the image `mailhelp-production:<version>-<commit>` from it.
2. Check the version in the image without network: `docker run --rm --network none --entrypoint python <image> -c "import mailhelp; print(mailhelp.__version__)"`.
3. Back up both Compose files, replace image and build path in them and check them with `docker compose config --quiet`.
4. Stop both containers (production with a 45-second grace period), only then archive the runtime directories of both instances; this gives a consistent state.
5. Start both containers without rebuilding, wait for the health checks and check the version in the running container. If a step fails, the backed-up Compose files are written back and the previous containers are started again.

Result on 18 Nov 2026: both health checks passed, version 7.8.1 in both containers, existing demo visitors were taken over without errors. Way back: copy the backed-up Compose files back, restore the backed-up runtime archives with the containers stopped and start the containers with the previous image, which is still present. Credentials stay in the instance's `.env` and are taken over neither into the source archive nor into the image.

Observation after the restart: Google refused to renew the calendar access (HTTP 400) because the refresh token of an OAuth app in the Google status `Testing` expires after seven days. The remedy is a new Google sign-in through the web interface; switching the app to the Google status `In production` helps permanently.

## Backups <!-- mailhelp-id:betrieb/sicherung -->

For a consistent backup, stop the service cleanly first. Copy the files only after it has fully stopped, then start Mailhelp again.

Back up `config.yaml`, `.env`, `prompts.yaml`, topic files, the data directory (`data_directory`, readable JSON state files) and, if needed, the log directory. `.env` contains credentials and must be kept private.

## Updating <!-- mailhelp-id:betrieb/update -->

Restart the service after installing a new version. Stylesheets and scripts are read at startup. Each page references the correct content hash for every file, even when an older service worker handles the initial request.

1. Stop Mailhelp. This is mandatory on Windows, which otherwise locks the executable.
2. Back up configuration, `.env`, prompts, topics and the data directory (see Backups).
3. Fetch the new version and install it in the same virtual environment: `python -m pip install -r requirements.lock` and `python -m pip install --no-deps -e .`.
4. Run `mailhelp --check --config-directory .`, then start the service.

New settings use their defaults without rewriting your `config.yaml`. New prompt stages are not silently inserted into a custom `prompts.yaml`; the corresponding release report explains how to adopt them.

## Retention <!-- mailhelp-id:betrieb/aufbewahrung -->

Mail content, history, diagnostics, verification records and learning logs follow the periods under `retention`; open items remain protected. Original emails in the mailbox are never deleted.

## Returning to an older version <!-- mailhelp-id:betrieb/rueckkehr-zur-vorversion -->

Before returning to a version older than 5.2.0, stop the service and run `mailhelp --prepare-rollback --config-directory .`. See the release report for the relevant version for details.

## Web Push from 6.8.1 <!-- mailhelp-id:betrieb/web-push-ab-681 -->

Settings shows nine check stages for the signed-in device. On iOS, open Mailhelp from the Home Screen as an installed web app over HTTPS. Enable server push under Setup, enter a valid VAPID contact and restart. Then enable the device. Missing mailbox channels can be added after an explicit, version-checked preview.

A test push transmits only a fixed neutral type. Provider acceptance and device feedback are separate states; check the actual system notification on the device. Enable the device again after a key change or 401/403. Errors 429, 5xx and network failures remain retryable. Your own changes and proposals already open before activation do not trigger a new push. Back up subscriptions, VAPID, activation times and version provenance in the persistent data directory. Details: [Release 6.8](../archiv/Release-6.8.md).

## Verified Inboxstride server state of 19 November 2026 <!-- mailhelp-id:betrieb/verifizierter-inboxstride-serverstand-vom-19-november-2026 -->

Production and the public demo run Mailhelp 7.9.3 from commit `70f671b04b84b91c2ddaab4b2a63b4a567aabbb7` with the image `mailhelp-production:7.9.3-70f671b`. The [German operating record](../Betrieb.md) lists containers, Compose projects, data locations, the isolated demo network and the public addresses; the secret-free templates are under [ops/server](../../ops/server/README.md). The central OAuth service of 8.0 is not in operation.

### Backup and update procedure of this release <!-- mailhelp-id:betrieb/sicherung-und-updateablauf-dieses-releases -->

Before the switch, both Compose files and the runtime data of the stopped production service and demo were backed up on the server. The new image was built, checked without network and switched demo first, then production; the previous images remain available. Two earlier attempts were rolled back and are recorded as such, not as the active state. A backup on the same server does not replace an encrypted external disaster backup.

### Acceptance and rollback limits <!-- mailhelp-id:betrieb/abnahme-und-rueckkehrgrenzen -->

Verified: both containers report 7.9.3, the demo is healthy, the public health and sign-in pages answer over HTTPS, both demo languages work and the demo cannot reach external addresses. A rollback restores the previous Compose files and image; never put a pre-update runtime backup over newer action receipts.

## Daily Dropbox backup since 19 November 2026 <!-- mailhelp-id:betrieb/taegliches-dropbox-backup-seit-19-november-2026 -->

A systemd timer runs a full server backup every day at 03:30 Europe/Berlin and uploads it over HTTPS to the operator's Dropbox folder. At the operator's request the archives include credentials and have no additional encryption. Active backup files are removed after 14 days in Dropbox and after two days locally; Dropbox's version history and deleted files are a separate layer. The first backup was downloaded again and checked; that is not yet a complete server restore. The [German operating record](../Betrieb.md) and the [backup guide](../../ops/server/Dropbox-Backup.md) list scope, tools and limits.

### Guides also on the server <!-- mailhelp-id:betrieb/anleitungen-zusaetzlich-auf-dem-server -->

A secret-free copy of the current documentation and server templates lives on the server with a manifest of checksums and is a required part of the daily backup. It is updated together with the repository after every verified server change.

### Clarified 14-day backup clean-up (19 Nov 2026) <!-- mailhelp-id:betrieb/praezisierung-der-14-tage-backupbereinigung-am-19112026 -->

The clean-up counts 14 calendar days in Europe/Berlin including the current day, so a late backup of the first day is removed on the 15th day as intended. Regression tests reproduce the former behaviour.

### Storage clean-up and IP certificate (19 Nov 2026) <!-- mailhelp-id:betrieb/speicherbereinigung-und-ip-zertifikat-19112026 -->

With approval, old images, the Docker build cache and the backup from before 6.2.5 were removed; the root file system went from 92 % to 44 % used. The images of 7.7.6, 7.8.1 and 7.9.3 and all other backups remain. The certificate for direct HTTPS access through the server address had no renewal; it is now issued via webroot like the domain certificates and renewed by its own cron job every six hours. The [German operating record](../Betrieb.md) lists the details, checks and the way back.

## Update to 7.9.5 and central sign-in service (19 Nov 2026) <!-- mailhelp-id:betrieb/update-auf-795-und-zentraler-anmeldedienst-19112026 -->

Production and demo run 7.9.5 from commit `2073ef0`. The central sign-in service runs as its own container behind `auth.inboxstride.de`, which forwards only the Google callback and the health check; its internal mTLS interface is reachable only from the Docker network that production joined. Secrets are stored encrypted, the private CA stays outside the container. Production is registered and the mTLS probe succeeded; its own Google access stays active until a target profile is explicitly switched with “Connect Google”. The [German operating record](../Betrieb.md) lists components, checks and the way back.

### Sign-in service and auth.inboxstride.de <!-- mailhelp-id:betrieb/anmeldedienst-und-authinboxstridede -->

The service runs without root, with a read-only file system and a health check; certificates are renewed automatically.

### Update of production and demo, binding of production <!-- mailhelp-id:betrieb/update-von-produktion-und-demo-anbindung-der-produktion -->

Both containers were backed up and switched to 7.9.5; production then received the `hosted_auth` settings and the service network. The pilot sign-in of a Google account is still open.

### Update 8.3.2 and host package updates <!-- mailhelp-id:betrieb/update-832-und-host-paketupdates -->

Production and demo run 8.3.2 (`mailhelp-production:8.3.2-86dcfc5`), where configured instances prefer the language set in `config.yaml` over the browser `Accept-Language` header while keeping explicit language switching via cookie. Every server deployment of a new Mailhelp version must also update all installed host packages (`apt-get update && apt-get upgrade -y`), verify the running `nginx` binary and check `/var/run/reboot-required`. On 22 Nov 2026, all 40 pending host updates were installed and verified after a controlled reboot onto kernel `7.0.0-44-generic` (`nginx 1.28.3-2ubuntu1.14`, 0 pending updates, all services active).

### Update 8.5.3 and polling loop <!-- mailhelp-id:betrieb/update-853-und-abrufschleife -->

On 24 Nov 2026 production and demo were updated to 8.5.3 (`mailhelp-production:8.5.3-241e23e`) after an offline `--check`, with a consistent backup under `/opt/mailhelp/backups/upgrade-8.5.3-20261124T064706Z`; health, version and all public endpoints were verified. No host package updates were pending and no reboot was required. An abandoned mail was still fetched again on every resume; 8.5.4 fixes the cause. Rollback: `mailhelp-production:8.5.1-6eefc1d` with the compose files of that backup.

8.5.4 (`mailhelp-production:8.5.4-1ea1c98`) was deployed the same day with the backup `upgrade-8.5.4-20261124T094338Z`. The abandoned mail was retried once, failed again on `max_llm_payload_bytes`, was saved and has not been fetched since. Rollback: `mailhelp-production:8.5.3-241e23e`.

## Customer instance `kunde` (25 Nov 2026) <!-- mailhelp-id:betrieb/kundeninstanz-kunde-25112026 -->

Set up on the operator's instruction for plan 8.7 AP5–AP7 as an operator test instance, not released to a customer. Production, demo and auth were not changed. Separate container `mailhelp-kunde` (`/opt/mailhelp-kunde`, image `mailhelp-production:8.7.2-e00a136`, port `127.0.0.1:8766`) behind `kunde.inboxstride.de` with its own Let's Encrypt certificate (renewal script `renew-mailhelp-kunde` and cron job). Customer mode comes from a root-owned `operator.yaml` mounted read-only. Valuation revision 1: 1 USD per EUR, markup 900 % (0.01 USD = 100 points), set with `--set-valuation 1 900` before the first setup. The instance is part of the daily backup. Checks: HTTPS 200, HTTP 308, unknown host 421; production and demo unchanged. The operator still completes the first setup with the code from `docker logs mailhelp-kunde-mailhelp-1`, entering the operator's own OpenRouter key. Rollback: `docker compose -p mailhelp-kunde down`, remove the nginx links and the cron file, restore the backup configuration from `config.yaml.before-kunde-20261125`.

### Update `kunde` to 8.7.4 (26 Nov 2026) <!-- mailhelp-id:betrieb/update-kunde-auf-874-26112026 -->

On 26 Nov 2026 `kunde` was updated to 8.7.4 (`mailhelp-production:8.7.4-4e86ee4`) after host package updates (`libexpat1`; no reboot required) and a backup under `/opt/mailhelp/backups/kunde-upgrade-8.7.4-20261126T061151Z`. `operator.yaml` now sets `learning_usd_per_million_tokens: "1.2"`, the highest token price measured in the production logs from 13 to 25 Nov 2026, so a learning run never exceeds its point limit. The instance still waits for the first setup; checks as above passed, production and demo unchanged. Rollback: restore `compose.yaml.before-8.7.4` and `operator.yaml.before-8.7.4` (8.7.2 rejects the new field) and run `up -d`.

### Update `kunde` to 8.7.9 (26 Nov 2026) <!-- mailhelp-id:betrieb/update-kunde-auf-879-26112026 -->

On the operator's instruction `kunde` runs `mailhelp-production:8.7.9-d15df13` since 26 Nov 2026 (no host package was pending, no reboot required; backup `kunde-upgrade-8.7.9-20261126T102954Z`). `mailhelp --check-instance` inside the container reports customer mode, valuation and price assumption as OK and the first setup and operator access as missing. The container is the only member of its network, mounts only its own runtime and the read-only `operator.yaml`, listens on `127.0.0.1:8766` only and runs as user 65532 without capabilities; production and demo mount nothing of it. Rollback: restore `compose.yaml.before-8.7.9` (image `8.7.4-4e86ee4`) and run `up -d`.

### Update `kunde` to 8.7.15 (27 Nov 2026) <!-- mailhelp-id:betrieb/update-kunde-auf-8715-27112026 -->

On the operator's instruction `kunde` runs `mailhelp-production:8.7.15-e63cb15` since 27 Nov 2026, after 15 host package updates (Kerberos, binutils, libpcap, python3-jwt; no reboot required) and a backup under `/opt/mailhelp/backups/kunde-upgrade-8.7.15-20261127T172930Z`. The instance stays in first-setup mode; `--check-instance` and the HTTP checks passed as for 8.7.9. Production, demo and the sign-in service are unchanged. Rollback: restore `compose.yaml.before-8.7.15` (image `8.7.9-d15df13`) and run `up -d`.

### Acceptance on `kunde` after the first setup (AP6, open) <!-- mailhelp-id:betrieb/abnahme-auf-kunde-nach-der-ersteinrichtung-ap6-offen -->

Only the operator enters the own OpenRouter key: read the code with `docker logs --tail 5 mailhelp-kunde-mailhelp-1`, finish the first setup with a synthetic test mailbox, check `customer_mode_active` in the log, pair an operator (`mailhelp --pair --operator`) and a customer device (`mailhelp --pair`), and run `mailhelp --check-instance` until it reports “Ready for acceptance.”. Then check acceptance 3 (mailbox, target profile, topics and notifications with preview and explicit confirmation) and a learning run of 10 emails in points, comparing the usage with the reported OpenRouter costs and the price assumption 1.2.

## Update of all instances to 8.8.7 (28 Nov 2026) <!-- mailhelp-id:betrieb/update-aller-instanzen-auf-887-28112026 -->

On the operator's instruction of 28 Nov 2026, production, demo and `kunde` run `mailhelp-production:8.8.7-9d00f43` (plan 8.8); the sign-in service stays `inboxstride-auth:7.9.5-2073ef0`. The offline `--check` against the production configuration passed. Host packages: `libsqlite3-0` was upgraded, no reboot required, nginx 1.28.3 runs from `/usr/sbin/nginx`, `nginx -t` passed; `fwupd` and `packagekit` were restarted. Backups: `upgrade-8.8.7-20261128T055331Z` (production and demo, containers stopped) and `kunde-upgrade-8.8.7-20261128T055414Z`. Checks: health and version 8.8.7 in all three containers; HTTPS 200 for `stefan.`, `kunde.`, the landing page and `auth.`; `kunde` HTTP 308 and unknown host 421; in a new demo visitor session the customer pages return 200 without operator details, while `/status`, `/abgleich`, `/auswertung`, `/diagnose`, `/hilfe` and `/einstellungen/allgemein` return 403. Unrelated to the update: since 25 Nov 2026 20:33 UTC Google has rejected the renewal of the production calendar access (`token_refresh_denied`, HTTP 400); the operator has to reconnect Google. Rollback: the compose files of the production/demo backup with image `8.5.4-1ea1c98`; for `kunde` `compose.yaml.before-8.8.7` (image `8.7.15-e63cb15`). Demo visitor sessions from before the update end once.

## Update of all instances to 8.9.5 (28 Nov 2026) <!-- mailhelp-id:betrieb/update-aller-instanzen-auf-895-28112026 -->

On the operator's instruction of 28 Nov 2026, production, demo and `kunde` run `mailhelp-production:8.9.5-c0635c4` (plan 8.9); the sign-in service is unchanged. The offline `--check` passed; no host package was pending, no reboot required, nginx runs from `/usr/sbin/nginx`. Because only 540 MB were free, the unused Docker build cache was pruned (1.49 GB; images and rollback points kept). Backups: `upgrade-8.9.5-20261128T100804Z` and `kunde-upgrade-8.9.5-20261128T100852Z`. Checks: health and version 8.9.5 everywhere, HTTPS 200, `kunde` 308 and 421, demo customer pages 200 and operator pages 403; production confirms LLM, Telegram, Todoist and IServ, while Google still rejects the token renewal (since 25 Nov 2026). Production uses its own `runtime/prompts.yaml` and `decisions_prompts.yaml`; the update does not change them, so the 8.9.5 prompt rules apply there only after those files are replaced deliberately. Rollback: the compose files of the backup with image `8.8.7-9d00f43`; `kunde` with `compose.yaml.before-8.9.5`.

## Update of all instances and the sign-in service to 9.0.1 (29 Nov 2026) <!-- mailhelp-id:betrieb/update-aller-instanzen-und-des-anmeldedienstes-auf-901-29112026 -->

On the operator's instruction of 29 Nov 2026, production, demo and `kunde` run `mailhelp-production:9.0.1-85352be` (plan 9.0) and, for the first time since 7.9.5, the sign-in service runs `inboxstride-auth:9.0.1-85352be` (activation protocol 2; protocol 1 stays available). The service was updated first: a dry run of the new image against a read-only copy of its state (no network) read schema 1 as schema 3 with all three connections and no activation; backups `auth-upgrade-9.0.1-20261129T060404Z` (state, compose, `.env`, logs) and, separately, its key and TLS material. The offline `--check` passed; no host package was pending, no reboot required, nginx runs from `/usr/sbin/nginx`. Instance backups: `upgrade-9.0.1-20261129T060453Z` and `kunde-upgrade-9.0.1-20261129T060530Z`. Checks: health and version 9.0.1 everywhere, HTTPS 200, `kunde` 308 and 421, demo customer pages 200 and operator pages 403; production confirms LLM, Telegram, Todoist and IServ, while Google still rejects the calendar token (since 25 Nov 2026) – with 9.0.1, **Reconnect Google** makes the new access effective immediately. Still open: publishing the updated landing privacy pages. Rollback: the backed-up compose files with image `8.9.5-c0635c4`; the sign-in service only together with its backed-up state (an old service cannot read schema 3) and tag `7.9.5-2073ef0`.

## Landing page: privacy pages published (29 Nov 2026) <!-- mailhelp-id:betrieb/landingpage-datenschutzseiten-veroeffentlicht-29112026 -->

On the operator's instruction of 29 Nov 2026, the published release `brand-legal-20261118T210536Z` was compared with `landing/` in Git: the privacy pages (scope `openid` from 9.0.1) differed, as did `README.md`, `ASSETS.md`, `build_site.py` and `lead_service.py` (line wrapping only). Release `20261129T063031Z-privacy-c52a983`, built from the committed files, was installed with `devtools/landing_install.py` (backup `pre-20261129T063049Z`; form service healthy, certificate unchanged, Mailhelp container unchanged). Checks: home page DE/EN, both privacy pages (with `openid`) and the terms 200, `www.` 308. Rollback: point `/opt/inboxstride/current` back to `brand-legal-20261118T210536Z` and restart `inboxstride`. Since 9.0.4 every deployment includes this comparison (`devtools/landing_release.py`).

## Update of all instances, the sign-in service and the landing page to 9.1.32 (29 Nov 2026) <!-- mailhelp-id:betrieb/update-aller-instanzen-des-anmeldedienstes-und-der-landingpage-auf-9132-29112026 -->

On the operator's instruction of 29 Nov 2026, production, demo, the customer instance `kunde` and the central sign-in service `inboxstride-auth` were updated to `9.1.32-9ffee69`, host packages were checked (nothing pending, no reboot required, nginx 1.28.3 running from `/usr/sbin/nginx`), and the landing page was compared and republished as release `20261129T130410Z-9ffee69`. All four containers run 9.1.32; HTTPS checks and a new demo session passed. The root file system is at 97 % because of older images, which were not removed without consent. Rollback: compose files from the backups named in the German section (image `9.0.1-85352be`), `AUTH_IMAGE_TAG=9.0.1-85352be` for the sign-in service and the previous landing release.

## Free trial accounts: provisioning and deletion (9.1.34, planned) <!-- mailhelp-id:betrieb/kostenlose-testaccounts-bereitstellung-und-loeschablauf-9134-geplant -->

Status 29 Nov 2026: `mailhelp-trial` and `mailhelp-trial-expire.timer` are installed and verified (see the 9.2.1 update below); the wildcard DNS record is still missing and no trial account exists yet. The trial agreement (`/en/trial-agreement/`) and the landing page privacy policy (“Transfers outside the EU”, deletion) are the basis. Every tester gets a customer instance like `kunde`, with a random name (`t` plus six characters), no personal data in host names, certificates or nginx files, and no server backup. The tool is `devtools/trial_instance.py`, installed as `/usr/local/sbin/mailhelp-trial`. Instances live in `/opt/mailhelp-trials/<name>/` (`trial.json` with the email address, `compose.yaml`, `operator.yaml` with `customer_mode: true`, from 9.3 `operator.env` with the OpenRouter key and central sign-in (root, 0600, passed only as `env_file`) and `hosted-auth/` with the instance certificate, `runtime/`), join the sign-in network `inboxstride-auth`, are registered at the sign-in service with host `<name>.inboxstride.de`, use loopback ports 8800–8899, nginx sites `mailhelp-<name>-http/-https`, a Let's Encrypt certificate renewed by `mailhelp-cert-renew@<domain>.timer`, the same valuation as `kunde`, and `mailhelp-trial-expire.timer` (daily 03:15 Europe/Berlin). Deletions are recorded without addresses in `deletions.jsonl`.

### One-time setup (before the first trial account) <!-- mailhelp-id:betrieb/einmalige-einrichtung-vor-dem-ersten-testaccount -->

Create a wildcard A record `*.inboxstride.de`; install the script and the `mailhelp-trial-expire` service and timer from `ops/server/`; never add `/opt/mailhelp-trials` to the backup configuration; create one OpenRouter API key with a credit limit per tester (recommended; a shared key is the operator's alternative, plan 9.3) and make sure prompt logging and OpenRouter's use of inputs and outputs are off; from 9.3 pass the key from a root-only file or standard input, never on the command line; the script needs the sign-in service under `/opt/inboxstride-auth` and stops it for a few seconds while registering or disabling an instance; free disk space first.

### Provisioning within 24 hours <!-- mailhelp-id:betrieb/bereitstellung-innerhalb-von-24-stunden -->

Check open requests at least daily with `lead_service.py pending` (`overdue: true` means the promised deadline has passed). For each request: `mailhelp-trial create --email <address> --openrouter-key-file <file>` (rolls back everything on failure, including the sign-in registration), pair an operator access, run `mailhelp --check-instance --online` (before the tester's setup only “first setup open” may be missing), create a customer code; from 9.3 the tester completes the four-stage first setup without an AI key and connects Google through the central sign-in; email the tester address, code, end date and available connections, then mark the request with `lead_service.py provisioned --email <address> --instance <name>`. Decline requests that cannot be accepted within 24 hours and delete them.

### Deletion <!-- mailhelp-id:betrieb/loeschablauf -->

A trial ends after 30 days (`--days`, at most 90), on the tester's request or when the tester withdraws consent to transfers outside the EU. The timer removes expired trials the following night; early ends are removed at once with `mailhelp-trial remove <name> --confirm <name>`. The script removes the container with network and logs, the sign-in registration (from 9.3 `disable`: instance blocked, its accesses ended and their refresh tokens deleted), the renewal timer, both nginx sites, the certificate, the trial request, local update and sign-in state backups `/opt/mailhelp/backups/<name>-*` and the instance directory with `operator.env` and certificate, verifies that nothing is left (otherwise `FEHLER`, exit code 1, safe to repeat) and writes the deletion record. Afterwards delete the tester's OpenRouter key and inform the tester.

### Deployment <!-- mailhelp-id:betrieb/deployment -->

After updating production, demo and `kunde`, run `mailhelp-trial set-image mailhelp-production:<version>`; runtime data stays. Rollback: the same command with the previous image.

## Update of all instances and the landing page to 9.2.1 (29 Nov 2026) <!-- mailhelp-id:betrieb/update-aller-instanzen-und-der-landingpage-auf-921-29112026 -->

On the operator's instruction, production, demo and `kunde` were updated to `mailhelp-production:9.2.1-988f55b`. The
landing page with the trial offer and plan 9.2 was published as release `20261129T193535Z-988f55b`, and the trial tool
and its daily expiry timer were installed. The sign-in service stays on 9.1.32 because its code is unchanged. Host
packages were already current. To free disk space, the operator approved deleting the update backups from 7.5.5 to
8.5.4. All images and later backups were kept. Checks: offline `--check`, health and version of every container,
HTTPS for all hosts, demo branding without Google in the CSP, landing pages and a rejected form request without
transfer consent. The first trial tool installation failed (no shebang, CRLF line endings); 9.2.2 fixes this. Rollback:
compose files from `upgrade-9.2.1-20261129T193943Z` (image `9.1.32-9ffee69`), `compose.yaml.before-9.2.1` for `kunde`,
the previous landing release, and disabling the expiry timer.

## Production Google access restored (30 Nov 2026) <!-- mailhelp-id:betrieb/google-zugang-der-produktion-wiederhergestellt-30112026 -->

Since 25 Nov 2026 Google refused to refresh the production calendar access (`token_refresh_denied`): refresh tokens
of an OAuth app in testing status expire after seven days. The operator's reconnect on 30 Nov 2026 was validated but
the sign-in service refused its activation (`connection_changed`), because it still held an active access for
`profile:1`/`calendar` from the Google pilot that production did not reference. After a separate backup of the
sign-in service state and secrets, that orphaned access was disconnected through the regular mTLS endpoint. The next
automatic retry activated the new access, Google accepted it, and no refusal has occurred since. The operator still
confirms the target calendar once. Version 9.2.3 fixes the cause in code; moving the Google app to production status
remains necessary to stop the weekly expiry.

## Update of all instances and the sign-in service to 9.2.3 (30 Nov 2026) <!-- mailhelp-id:betrieb/update-aller-instanzen-und-des-anmeldedienstes-auf-923-30112026 -->

On the operator's instruction, the sign-in service, production, demo and `kunde` were moved to `9.2.3-8c7222e`
after host package upgrades (`rsyslog`) and nginx checks. The landing page was already current. Each target was
backed up first (sign-in service state and secrets separately). All four containers are healthy; production sees the
new `slot` feature, and the central and local view of the Google calendar access match. The only open step is the
operator's confirmation of the target calendar. Rollback uses the previous image tags `9.1.32-9ffee69` (sign-in
service) and `9.2.1-988f55b` (instances).

## Update of all instances and the sign-in service to 9.3.1 (30 Nov 2026) <!-- mailhelp-id:betrieb/update-aller-instanzen-und-des-anmeldedienstes-auf-931-30112026 -->

On the operator's instruction, the sign-in service, production, demo and `kunde` were moved to `9.3.1-bba6803`
(plan 9.3, includes 9.2.5). No host packages were pending; nginx checks passed and the landing page was current. Each
target was backed up first (sign-in state and secrets separately). All four containers are healthy, production
confirmed its accesses and reaches the sign-in service over mTLS, and the trial tool was reinstalled. Switching
`kunde` to the operator's AI access and central sign-in (plan 9.3, AP6) was not part of this deployment; `kunde`
needs a new pairing code because sessions of its earlier setup carried no role. Rollback uses image tags
`9.2.3-8c7222e` and `compose.yaml.before-9.3.1`.

## Operator AI access for `kunde` (1 Dec 2026) <!-- mailhelp-id:betrieb/ki-zugang-des-betreibers-fuer-kunde-01122026 -->

On the operator's instruction, `kunde` received the operator's OpenRouter key in `/opt/mailhelp-kunde/operator.env`
(root, 0600), passed to the container as `env_file` (part of plan 9.3, AP6). `--check-instance --online` confirms the
key is set and accepted by OpenRouter; central sign-in for `kunde` is still missing. The key is neither in Git nor in
the server documentation. Rollback: restore `compose.yaml.before-operator-env`, `up -d`, delete `operator.env`.

## Central sign-in for `kunde` (1 Dec 2026, plan 9.3, AP6) <!-- mailhelp-id:betrieb/zentrale-anmeldung-fuer-kunde-01122026-planung-93-ap6 -->

With the operator's approval, `kunde` received an instance certificate, was registered at the sign-in service and
joined the network `inboxstride-auth`; `--check-instance --online` reports every operator line `OK`. Key model decided:
one shared OpenRouter key for customer instances and trial accounts. A script read from standard input stopped the
sign-in service for about 15 seconds; it was restarted at once. The existing setup draft still offered own Google
client fields, fixed in 9.3.4.

## `kunde` on 9.3.4 and 9.3.5, demo video for Google verification (1 Dec 2026) <!-- mailhelp-id:betrieb/kunde-auf-934-und-935-demovideo-fuer-die-google-verifizierung-01122026 -->

`kunde` was moved to 9.3.4 (setup drafts started before the central sign-in now offer it) and 9.3.5 (reconnecting
after a disconnect no longer fails); production, demo and the sign-in service stayed on 9.3.1. Each step was backed up
and checked with `--check-instance --online`. `kunde` is now connected to a separate Google test account. The English
demo video for Google's verification (consent with the three calendar scopes and the client ID in the address bar)
is kept by the operator outside Git.

## Sign-in service and `kunde` on 9.3.8, landing page, retention (2 Dec 2026) <!-- mailhelp-id:betrieb/anmeldedienst-und-kunde-auf-938-landingpage-aufbewahrung-02122026 -->

On the operator's instruction (fix open issues, `kunde` uses Google Tasks), the sign-in service and `kunde` were moved
to `9.3.8-42162fe` (Google Tasks through the central sign-in, includes 9.3.7); production and demo stayed on 9.3.1.
Host packages were updated (git, jq, libexpat1, libsasl2, libslang2), nginx checks passed and no reboot is required.
Each target was backed up first; the sign-in service is healthy and now announces `google_tasks`, `kunde` reports every
operator line `OK`. The landing page release `20261202T082959Z-42162fe` publishes the updated privacy policy (`tasks`
scope). The backup retention rule (three per target) was applied for the sign-in service, `kunde` and the landing page;
production and demo were not updated and not cleaned. Google Tasks on `kunde` still needs the Tasks API and scope in the
Google Cloud project, then reconnecting Google. Rollback: image tags `9.3.1-bba6803` / `compose.yaml.before-9.3.8`.

## Production and demo on 9.3.8, old images removed (2 Dec 2026) <!-- mailhelp-id:betrieb/produktion-und-demo-auf-938-alte-images-entfernt-02122026 -->

On the operator's instruction, 9.3.4–9.3.9 were pushed and production and demo moved to `9.3.8-42162fe`; all four
containers now run 9.3.8. 24 versioned images from 7.7.6 to 9.1.32 were removed (free space 630 MB → 4.0 GB). Both hosts
are healthy and production confirmed its accesses; the known missing calendar access and one failing draft mail are
unchanged. After the operator's explicit confirmation, the older production/demo update backups were deleted; the three newest
sets remain (free space 6.8 GB). Rollback: compose files from `upgrade-9.3.8-20261202T091732Z` (image `9.3.1-bba6803`).

## kunde with Google Tasks, Google verification video (2 Dec 2026) <!-- mailhelp-id:betrieb/kunde-mit-google-tasks-video-fuer-die-google-verifizierung-02122026 -->

On the operator's instruction, `kunde` (image `9.3.8-42162fe`, unchanged) was switched to Google Tasks and the Google
verification video was recorded again with the Tasks scope. No deployment. The first attempt failed with
`activation_failed`: a read-only diagnosis showed `403 accessNotConfigured` because the Google Tasks API was not yet
enabled in the Cloud project; the configuration stayed unchanged (reason for Planung 9.4). After the operator enabled the
API, the second attempt succeeded: the draft of `kunde` now holds `google_tasks` with its task list, Google is connected
through Inboxstride, and the initial setup is still open. Rollback: set the task service back to Todoist and remove the
grant in the Google account.

## Production, demo and `kunde` on 9.4.0 (3 Dec 2026) <!-- mailhelp-id:betrieb/produktion-demo-und-kunde-auf-940-03122026 -->

On the operator's instruction, 9.4.0 (`32182ca9`) was pushed and production, demo and `kunde` moved to
`mailhelp-production:9.4.0-32182ca`; the sign-in service stays on `9.3.8-42162fe` because 9.4 does not change it. Host:
17 packages upgraded (util-linux family, libnghttp2, libgpgme), `nginx -t` successful, no reboot required. Backups:
`upgrade-9.4.0-20261203T055624Z` (production/demo) and `kunde-upgrade-9.4.0-20261203T055709Z`. All hosts are healthy and
report 9.4.0; the landing page was already current. Production now reports the missing calendar access with its cause
`target_pending` (profile 1 signed in, no target calendar chosen). Rollback: compose files from the backup or
`compose.yaml.before-9.4.0` (image `9.3.8-42162fe`).

## Production, demo and `kunde` on 9.5.0 (3 Dec 2026) <!-- mailhelp-id:betrieb/produktion-demo-und-kunde-auf-950-03122026 -->

On the operator's explicit instruction, commit `ddaf5a12` was pushed to `origin/main` and all three
Mailhelp instances moved to `mailhelp-production:9.5.0-ddaf5a1`. Auth remains on `9.3.8-42162fe`.

### Checks before deployment <!-- mailhelp-id:betrieb/pruefungen-vor-dem-wechsel -->

Python: 7,207 passed, one skipped, 100% line and branch coverage, then five separate load tests passed.
Browsers: 1,036 passed, 234 parameter-dependent skips, 100% JavaScript block coverage. Static checks passed.
The initial failed full run and its corrections are documented separately in Planung 9.5.

Host updates: `apt-get update && apt-get upgrade -y`, no packages upgraded, three libdrm packages
still deferred by Ubuntu phasing, no holds. nginx 1.28.3 active, configuration valid, live binary
`/usr/sbin/nginx`, no reboot required. Docker 29.1.3, Compose 2.40.3, Ubuntu 26.04.1 LTS. Certbot
v5.10.0 is current; pinned Python 3.12.16 image checked/pulled. Landing comparison reports
**LANDING_AKTUELL** for `20261202T082959Z-42162fe`; no landing/legal text changes published.

### Release and consistent backups <!-- mailhelp-id:betrieb/bereitstellung-und-konsistente-sicherung -->

Release archive SHA-256: `8d400e4632db78d764d8b66463f7f05a6fea406fd25b0020cdbc553eb70b7975`.
Built from the committed sources in `/opt/mailhelp/releases/9.5.0-ddaf5a1`. Offline image version
and configuration check passed. The first read-only check failed only because its log directory
was also read-only; rerunning with `--log-directory /tmp/mailhelp-95-check` succeeded without changing
production data. Consistent backups with containers stopped: `upgrade-9.5.0-20261203T072938Z`
(production/demo) and `kunde-upgrade-9.5.0-20261203T073049Z`; previous image `9.4.0-32182ca`.
Compose validation, version checks, health and HTTPS succeeded. See the German entry for exact
paths and reproducible deployment steps. Archives contain private state and remain outside Git.

### Results after deployment <!-- mailhelp-id:betrieb/ergebnis-nach-dem-wechsel -->

At 07:31:09 UTC the old vanished draft identity was durably skipped with `message_not_found`.
The next cycle searched 53 folders across all three IMAP accounts, queued 25 messages and successfully
processed at least 20 without another `mail_failed` during the initial observation through 07:33 UTC.
No queue files were manually deleted. Extended observation: at least 58 successful processing
completions. At 07:39:17 UTC one summary failed with retryable `provider_response_invalid`, reason
`output_token_limit`. Processing of the next message began at 07:39:23 and further completions and
poll cycles followed. This isolated provider error does not reactivate the global fetch halt.
No prompts or token limits were changed by this deployment.
The separate calendar `target_pending` warning is unchanged. All operator online checks of `kunde`
pass; initial setup and operator access remain open as before. No calendar/task writes were triggered.

All five backup sets per updated target passed gzip integrity and tar readability checks. The four
older sets (production/demo 9.2.3/9.3.1, `kunde` 9.3.4/9.3.5) remain pending explicit deletion approval.
Disk after deployment before pruning: 5.7 GB free. Before rollback, stop the services and inspect
JSON mail states for `error.code: message_not_found`: 9.4 cannot read that new value. Refuse an
automatic rollback if found or if state cannot be read. Otherwise restore the backed-up compose
files and verify version, health and HTTPS; do not overwrite newly processed state with an old full
backup, which could permit duplicate actions. See the server manual for the compatibility guard.

The secret-free server documentation copy was synchronized: 26 explicitly selected documentation
and Git-tracked `ops/server` files, archive hash and every extracted SHA-256 verified.
`MANIFEST.txt` records the documentation version, Git state and deployed images; the final committed
state is synchronized again from `git archive`. The active backup configuration explicitly includes
`/opt/mailhelp/server-docs`.
