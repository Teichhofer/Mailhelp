# Everyday operation <!-- mailhelp-id:bedienung/alltagsbedienung -->

Tested for Mailhelp 11.0. What to do in everyday operation: review and decide on Proposals, read Mails,
answer follow-up questions, and track the State of entries.

## Open decisions <!-- mailhelp-id:bedienung/offene-entscheidungen -->

**Open** shows all proposals that need a decision. Each card names kind (task
or event), title, times, target and the evidence from the email. On large screens the
list is on the left and the selected proposal on the right; the `A` key creates the selected proposal.
The **Source evidence** (the email with attachments) is expanded immediately from 1024 px width, on
narrower screens initially collapsed; its heading names the sender and number of images.

Above the list are the quick filters and below them search, sort order and grouping.
The search covers proposal titles, subjects and senders. If four of twelve proposals match
your search, the heading shows 4 of 12. The sort order offers “Newest email first” (default, by receipt at
Mailhelp), “Oldest email first” and “Next event / next deadline first”; entries without a date
are at the end. “Group by what is needed” divides into “Question needed”, “Ready to
confirm” and “Further check needed”. All settings are in the address and remain on
reload; “Reset” shows everything again. The bar only changes the display.

| Button | Effect |
| --- | --- |
| **Add as task** / **Add to calendar** | creates exactly this version immediately (no undo) |
| **Dismiss** | no creation |
| **Already done** | mark as done, no creation |
| **Send answer** | answers a question or changes fields (“Title: …”, “Location: …”) |
| **End editing** | discards a started change |
| **Repeat duplicate check** | after a failed check for existing entries |
| **Create again** | only after a question, if the same entry was already created earlier |
| **Create anyway** / **Already in the calendar** | only after a question, if a similar event is in the calendar (from 9.12.1) |

The bottom navigation remains on the phone even when scrolling at the visible
screen edge. The safe distance to the Home indicator remains clear. Via “More”
among other things Status and Settings can be reached.

### Day overview <!-- mailhelp-id:bedienung/tagesuebersicht -->

From 9.10.6 the card **Today** stands above the open decisions, on the phone directly below them so that the first decision stays on the first screen. Folded, it names the day in one line, for example “1 event · 2 due tasks (1 of them overdue) · 3 important messages”; unfolded, it lists today's events, due and overdue tasks and today's important messages. Each row leads to its proposal or email. The open decisions themselves are in the list; the card says how many of them are due today or overdue. A message only shows a date as its **deadline** if that date has not passed. Once unfolded, it stays open when new results arrive. The day follows the configured time zone: an event over midnight appears on both days, an all-day event only on its days, and a task due before today is marked “overdue”. The overview shows what Mailhelp has created or wants to create; opening it reads neither the calendar nor the task list and calls no AI. If a calendar or task list needs a sign-in, or no calendar is connected, this appears under **Data gaps** with a link to the connection. While you search or filter the list, the card is hidden.

### The next seven days <!-- mailhelp-id:bedienung/die-naechsten-sieben-tage -->

From 10.2.1 the link **The next seven days** at the end of the card **Today** leads to the page `/woche`. It shows today and the six following days in the configured time zone, also across a month change and the clock change: on a Friday it runs to Thursday. For each day it lists **Events**, **Tasks**, **Reply deadlines** (email follow-ups) and **Follow-ups** (planned reminders with their stage). Each row leads to its proposal, its email or the follow-up and is marked **Proposal** (still to decide) or **taken over**. Whatever was due before today is listed separately under **Overdue**. An event over several days appears on every day with “day … of …” and counts once in the header line. Tasks and reply deadlines marked done drop out. Like the card, the page only reads the stored state; a calendar that needs a sign-in is listed under **Data gaps**.

### Editing proposals directly <!-- mailhelp-id:bedienung/vorschlaege-direkt-bearbeiten -->

From 9.10.9 every open proposal card has the section **Edit** (on the desktop in the detail view to the right of the list). There you change title, date and time, for tasks the due date; with several target profiles you also choose the target. A moved event keeps its duration; an all-day event moves by whole days. If something is missing or a value is wrong, the note appears right at the field – for example an empty title, a missing time or a time that does not exist because of the clock change. **Save change** creates a new version; nothing is created until you confirm it, and a confirmation of the old version no longer counts. If the proposal changes while you type – for example in Telegram or a second window –, your draft stays. On saving, Mailhelp then shows **Proposal changed in the meantime** with the current state next to your entries; nothing is saved until you choose **Save change** again for the new version. All fields (description, place, video link) are still edited with **Edit fields** in the detail view.

### Calendar <!-- mailhelp-id:bedienung/kalender -->

From 10.6.2 **Calendar** (`/kalender`) shows any week with the events of your connected calendars and the event proposals from your emails. The page only reads: it enters nothing, moves nothing and calls no AI.

1. It opens with the current calendar week. **Back**, **Today** and **Next** or a date lead to another week. With several targets you choose under **Calendar** which ones are shown.
2. Every entry says in words what it is. **Calendar** is what the provider has. **Proposal** is something Mailhelp has only proposed. With **Change open** the event stays in its place and names the proposed new time; there you also see **Move proposed**. You still approve on the proposal card the link leads to.
3. **Check pending** means that an entry is being created or changed, or that the result is unclear. **Check difference** means that Mailhelp entered the event but the calendar no longer lists it there. **Last known state, unchecked** appears while the calendar cannot be read completely.
4. Private and confidential events of other people appear only as **Busy** with their time.
5. A calendar that could not be read, or only in part, is named above the days with the reason, the time of the check and the next step. The events of the other calendars stay visible. An empty day then does not mean that it is free.

From 10.6.3 **Month** and **Week** change the view; the date and the chosen calendars stay as they are. The month shows complete weeks, so it includes the last days of the previous month and the first days of the next one. The table holds up to three entries per day. **3 more** or the number of the day leads to the complete list of that day further down the same page; the week number at the start of a row and **Show week** open the week. On a phone you see the list of days right away instead of the table.

The page [The next seven days](#die-naechsten-sieben-tage) remains the quick look at events, tasks and deadlines without reading a calendar. From there and from the calendar day of a proposal, **Show the week in the calendar** leads here.

### Preparing for an event <!-- mailhelp-id:bedienung/einen-termin-vorbereiten -->

From 10.6.5 **Open preparation** at a calendar entry leads to a page with everything Mailhelp knows about exactly this event. The entry is checked in the calendar once more before it is shown.

- **Event** names start, end, time zone, place, calendar and the time of the check.
- **What has changed?** shows confirmed changes with the old and the new time. Open proposals, newer invitations and differences are listed separately and do not change the event.
- **Still open** lists tasks and reply deadlines from the related emails and their case.
- **Messages** starts with the latest email. **Possible further messages** holds emails that do not certainly belong here. **Use for this view** opens one for this look only.
- **Documents** leads to the preview and the original of attachments as long as the email and the file are stored.

**Back to the calendar** takes you to the same day with the same selection. The link to an event is valid for two hours and only while you are signed in on this device. After that, and after a restart, open the event again from the calendar. While the calendar cannot be reached, the page shows neither old times nor documents. Private events of other people have no preparation.

### Calendar day before taking over <!-- mailhelp-id:bedienung/kalendertag-vor-der-uebernahme -->

From 9.12.0 every event proposal with a date has the link **View calendar day** in the section **Edit**. The page reads the day from the calendar of the chosen target and places the proposal on it: all-day entries first, then all events by time, the proposal itself as **This proposal**. If an entry overlaps the proposal, this is written next to it; all-day entries never overlap. Events reaching over midnight carry “from the day before” or “until the next day”. Private events of other people appear only as **Busy**, without title and place. On the days of the clock change the page names the change; a time that does not exist on this day is not moved silently but named as a note.

With **Date**, **Time** and – with several target profiles – **Target** you try another day or target; **Update preview** shows the new day, **Previous day** and **Next day** page through. The page only reads: opening it and every preview create no entry and save nothing. Under **Use these details**, **Save change** saves the values shown as a new version, which like every change still needs your confirmation. If the calendar could not be read, the page says so explicitly – a day that was not read never looks like a free day.

### Swiping on the phone <!-- mailhelp-id:bedienung/wischen-auf-dem-telefon -->

On release, the final finger position counts. Pulled to the right or left beyond the threshold, it triggers the displayed action; normal scrolling and a swipe canceled by the browser send nothing.

On a smartphone and tablet, you swipe right to create an Event or a Task, and left to Dismiss a suggestion. The card follows your finger even diagonally. **To the right** creates (or “Relevant”), **to the left** dismisses (or “Irrelevant”). Below the card are the icon and wording of the action. From about 40 % of the card width, it is triggered on release. A short, fast swipe is also enough if it covers at least half the distance and continues in the same direction. Steeper pulling continues scrolling the list; a swipe from the screen edge remains reserved for the system gesture.

Without triggering, the card springs back. When triggered, it flies to a narrow Result strip. This shows “Processing …” and is replaced by the server result. If the server rejects, the card returns with the error message. If the response is interrupted, the status check remains active; Mailhelp sends nothing again.

If a suggestion first needs clarification, a lock appears on the right. There the card moves like a rubber band; on release, a hint states the reason. Dismissing remains possible. Unsent text blocks both directions until you send the reply or empty the field. Input fields and horizontally scrolling areas keep their controls. A normal tap on the title, link, or button still works. Mouse and wide screens from 1024 px do not use the gesture.

On first visit, a fully visible, decidable card moves gently once after a short pause. This does not trigger an action. The line below explains the directions. “×” (Close hint) or the first successful swipe ends both on this device; a hint already closed earlier remains closed. With “Reduce motion” in the system, there is no demonstration, tilt, or flight animation. The card still follows the finger directly. Without JavaScript, the forms and buttons remain the complete operating path.

On the phone, you read the title and sender/Time before the actions. The numbers for “Open decisions” and “Open” update after the decision, even with set filters. After the last decision, “All done” appears. Filter chips fading to the right can be pushed further sideways; the active filter is kept visible when opening. Explanations about relevance can be found under “What do these decisions mean?”.

## Follow-up questions and contradictions <!-- mailhelp-id:bedienung/rueckfragen-und-widersprueche -->

For changes or cancellations of an existing event, the button is called **Update existing
event** or **Cancel event**. If a change matches multiple events, you use “This event means: …” to select the right one.

If another email brings different fields for the same event or the same task, the follow-up question names both values and their origin, for example “Contradiction for the end time:
previously 16:30, according to email “Parents' evening” from 08.11. 19:30. Which end time should apply?”.
Both values are shown side by side on the card. A button such as “Keep 18:30”
or “Take 20:30” sets the value with one click and creates a new version; it is only created once you confirm this
version. For a completely different value, you change the suggestion or reply freely.
In Telegram, the same values appear in the message and as buttons below.

If the email names a weekday that does not match the date (such as Tuesday, 19.11.2026, for a Thursday),
Mailhelp first asks “Weekday and calendar date contradict each other.” The question stays open until you name
the right day; an end time alone does not answer it. Weekdays in quoted older emails do not count.

### Evidence per field <!-- mailhelp-id:bedienung/beleglage-je-angabe -->

From 10.5.0 each card shows under **Evidence** how well the date, time and place of an event or the deadline of a
task are backed by the email. In the list it is under **Description and evidence**, on the proposal page directly on
the card.

- **✓ stated explicitly:** The value appears like this in the email, such as *6.11.2026* or *17 Uhr*.
- **≈ derived, not literally in the text:** Mailhelp inferred the value, for example from "next Friday".
- **⚠ contradictory:** The email names another value as well, such as a second time, or merged emails disagree. The
  closed card then carries the note *⚠ Time contradictory*. The end of the event, the end of a range such as
  *1:00 to 2:00 pm*, a replaced time (*instead of 9:30*), time stamps with seconds from the header of a forwarded
  email and the times of other proposals of the same email do not count as a contradiction.
- **– not stated:** The field is missing.
- **✎ entered by you:** You changed or chose the value, and the email does not back it alone. If a correction only
  changes the time, the notes for the other fields stay as they were.
- **Source no longer readable:** The email text is no longer stored, for example after the retention period.

**Show passage** folds out the backing passage of the email, both passages for a contradiction. If the source is no
longer available, for instance because the release of sent messages was revoked, the note stays but no passage is
shown. Mailhelp shows no percentages here, only checked statements.

### Changed invitations <!-- mailhelp-id:bedienung/geaenderte-einladungen -->

From 9.11.1 Mailhelp recognises a new revision of a calendar invitation by its identifier (UID) and revision number (SEQUENCE). If Mailhelp created the event of an earlier revision, the new revision becomes a change of exactly that entry; if there are several such entries, you choose the right one. If the invitation changes only one event of a series, Mailhelp looks for exactly that event by its original start – the other events of the series stay unchanged. An older revision that arrives after a newer one changes nothing and appears as already existing. The card shows “Current and new event” side by side in the time zone of the calendar entry. Nothing is written until you confirm this version.

### Cancellations <!-- mailhelp-id:bedienung/absagen -->

From 9.11.2 only an explicit cancellation of the event itself becomes a proposal to cancel it in the calendar. If the cancellation appears only in a quoted earlier email or someone writes *I can't attend*, no proposal is created. If the email only asks (*Is the parents' evening cancelled?*) or supposes a cancellation, the proposal stays uncertain and open with a question. If the sender of a calendar invitation cancels it, this affects exactly the entry Mailhelp created for that invitation – for a series only the cancelled event. If the cancellation comes from a different sender than the invitation, Mailhelp asks first. If the event is already cancelled or deleted, the proposal appears as already existing and nothing is deleted a second time. Right above the confirmation the card says what happens: which entry is cancelled with which time and time zone, for a series “Only this event of the series”, and that no other entry is changed. An instruction in the email to delete something automatically does not replace your confirmation.

### Video link for an existing event <!-- mailhelp-id:bedienung/videolink-fuer-einen-bestehenden-termin -->

If an online event is already in the calendar without a dial-in link and a later email provides the link, Mailhelp does not create a second event. The card shows “Update existing event: add video link” with the link; only **Update existing event** writes it into the description of the existing event. Title, times, attendees and your notes stay unchanged.
If the event already has a different conference link, Mailhelp asks which one applies; the old link is only replaced after your choice and confirmation. If the same link is already there, the proposal stays “Already exists”. Only addresses of known providers such as Zoom, Microsoft Teams, Google Meet or Webex count as conference links, not registration or organiser pages.

A proposal that an older version already closed as existing although it contains a link offers **Compare with calendar again**. This compares the link with the current calendar and creates at most a new version, which you confirm separately.

## Proposal review <!-- mailhelp-id:bedienung/vorschlagsabgleich -->

If Mailhelp holds two Proposals for the same thing or an Email brings additional Fields for an existing Proposal, you decide in the **Proposal review** (`/abgleich`):

- **Add to this entry:** Adds the Fields from one Proposal to the existing entry. No second entry is created; you then confirm the supplemented Proposal under Open.
- **Keep as a separate proposal:** Both remain separate Proposals under Open.
- **Adopt permanent acceptance:** Remembers a fixed assignment rule for future Proposals.

If Mailhelp has submitted the assignment itself for review, the recommended button is highlighted.

### Corrections and contradictions between emails <!-- mailhelp-id:bedienung/korrekturen-und-widersprueche-zwischen-mails -->

From 10.3.2, Mailhelp applies an explicit correction – such as “Correction: Tuesday 11 am” to “Monday 10 am” – to the existing proposal when it is clearly assigned: in the same conversation, from the same sender and to exactly one matching proposal. The card then shows under **Corrected by a later email** the previous and the new value for time, deadline, place or video link, each with the email it comes from. Like every change, this creates a new version that you confirm again.

If the correction comes from another sender or fits several proposals, Mailhelp changes nothing and presents it for decision (proposal review or a contradiction with both values and sources). If a later email only quotes the old text, that does not count as a new statement; the correction stays. If the event is already in the calendar, a change proposal results, and the calendar entry changes only after your new confirmation. Events of the same name on different days stay separate.

### Similar events in the calendar <!-- mailhelp-id:bedienung/aehnliche-termine-im-kalender -->

From 9.12.1 Mailhelp also recognises an event in the calendar when it is named differently there – for example *Info evening for parents of 5b* and *Parents' evening class 5b*. What is unambiguous still counts first: an entry already created via Mailhelp, the same invitation or the same title. If nothing is found that way, Mailhelp compares the events of the same day: similar title, same class or group, time, place, whether the sender of the email takes part in the event and whether the entry was created from an earlier email of the same thread. Events of other days are never compared; equally named events of different weeks stay apart, as do *parents' evening 5b* and *parents' evening 7a*.

The card names the event found and every reason, for example “similar title” and “same time”. Such a match closes nothing: before anything is created, Mailhelp asks on the web and in Telegram. **Create anyway** creates the event anew, **Already in the calendar** records it as done without creating anything.

### Reminder before the event <!-- mailhelp-id:bedienung/erinnerung-vor-dem-termin -->

From 9.12.2 Mailhelp suggests a reminder for every new event that suits the kind of event and names the reason on the card: three hours before travel, one hour before doctor's appointments, offices and exams, 30 minutes before school events, ten minutes before video calls. If the email calls the event important, the reminder comes twice as early, at least one hour before. The minutes of the calendar reminder set for the target are the shortest lead; if “Add calendar reminder” is switched off, Mailhelp suggests none. All-day events remind you on the evening before at 18:00 local time.

In the editing area of the card you choose another lead under “Reminder”, “No reminder” or the “Suggestion by Mailhelp” again. Like every change this makes a new version that you release again; the earlier release no longer counts. If Mailhelp changes an event that is already in the calendar, its reminder stays as it is (“Reminder: stays as in the calendar”), so it does not appear twice.

### Steps of a task <!-- mailhelp-id:bedienung/teilschritte-einer-aufgabe -->

From 9.12.3 a complex task can be divided into steps. In the editing area of a task, “Edit steps” leads to a page of its own: there you change the main task and each step with the passage of the email it comes from (“Source in the email”). An empty text removes a step, “New step” adds one. If the description of the task lists several points, Mailhelp suggests them as steps; only saving takes them over. Like every change this makes a new version that you release again – a changed list makes the earlier release invalid.

From 10.5.1 Mailhelp also finds steps in running text: if a sentence strings several actions together – such as *fill in the form, have it signed and return it by Friday* – the analysis already suggests them as steps. This follows fixed rules without an extra model call; a simple task stays undivided, and a step already in a list appears only once. A part that only repeats the task itself or only says to do it (*complete it on time*) is no step. Before the release the card names how the target service creates the steps. At most 20 steps are taken over; the card names the number of the rest. “Discard all steps” on the steps page removes the list, the task itself stays.

Google Tasks and Todoist create the steps as subtasks below the main task, one after the other. Microsoft To Do, CalDAV lists and Notion have no subtasks; there the steps appear as a list in the text of the task. The page shows under “Preview at the provider” how the task will look there.

If the connection or Mailhelp breaks off in the middle, Mailhelp first checks on the next pass which steps are already at the provider and creates only the missing ones – as long as your release still holds. A step whose request may have reached the provider is only looked up and never sent a second time. Telegram reports how many steps were created.

## After creation <!-- mailhelp-id:bedienung/nach-dem-anlegen -->

Open the proposal for a rescheduled Google event to review the previous values, last checked values and correction. Only a separate confirmation authorizes the correction. The same time limit applies as for removing a new entry. If the response was lost, check again to read the event without repeating the change. Review later edits, deletions and changes without a verified previous state directly with the provider.

Mailhelp retrieves every written entry fresh from the provider:

| Display | Meaning |
| --- | --- |
| Saved – entry being verified | written, verification retrieval running |
| Created and verified | the provider shows the entry with the confirmed fields |
| Entry not yet confirmed | not findable or retrieval not possible; the reason is stated |
| Entry present, fields differ | Table “Confirmed / At the provider” |
| Calendar file provided – transfer to the calendar not verifiable | file sent via Telegram |

**Check again** reads only once more; Mailhelp never changes, repairs, or repeats a
creation.

### Remove created entries again <!-- mailhelp-id:bedienung/angelegte-eintraege-wieder-entfernen -->

If you accidentally confirmed a suggestion or the occasion no longer applies, you can delete the entry from the calendar or task list again within a deadline (by default 10 minutes after creation, configurable via `targets.removal_window_minutes`):

- **Web interface:** On the result card (“Your action”) and on the suggestion detail page, the **Remove entry again** button appears during the deadline. It leads to a confirmation page that shows title, time and target. With **Really remove entry**, the entry is deleted at the provider; **Cancel** returns without changes. After the deadline expires, the direct link to the provider (“Open in calendar” or “Open task”) appears instead.
- **Telegram:** Under the message “✅ Created …”, the **Remove again** button appears. A click asks for confirmation (“Really remove: …?” with “Yes, remove” and **Cancel**).
- **Security:** If the entry at the provider has meanwhile been changed manually (e.g. by a family member), Mailhelp refuses deletion in order to protect third-party changes.
- **History:** A removed suggestion is marked in the History and under “Recently done” as **Removed again** and does not count as accepted in the acceptance rate.

## Follow-ups and Reminder Stages <!-- mailhelp-id:bedienung/wiedervorlage-und-erinnerungsstufen -->

Under **Follow-up** (`/wiedervorlage`) Mailhelp reminds you of open emails, tasks and events according to your
rules. Switch it on under **Settings → Notifications → Follow-up** (off by default).

- **Rules:** For each kind (email, task, event) and importance (normal, important) you set stages, e.g.
  `2d@09:00, 0d@09:00`: two days before and on the due day, each at 9 am. `-1d@09:00` reminds again the day
  after as long as nothing is done. At most four stages.
- **Channels and quiet hours:** The category **Follow-ups** under **Setup → Notifications** decides on Telegram
  and web push. During quiet hours the reminder waits until they end.
- **Preview:** Every open row names the date, time and stage of the next reminder.
- **Single items:** **Save stages** replaces the rule for this item only, **Use the rule** goes back, **No reminder**
  stops the reminder. **Done** ends further reminders; **Reopen** undoes that.
- **Emails:** On the email page, **Follow-up** sets a date, optionally a time, and the importance.
- **Local only:** Follow-ups are Mailhelp reminders. They never create an entry in the calendar or task list;
  that still needs the explicit confirmation.
- **Other devices:** If a follow-up was changed on another device in the meantime, Mailhelp refuses the action
  and shows the new state.
- **Moved dates:** When a date changes, Mailhelp plans again; reminders for the old date are dropped. After a
  restart nothing is sent twice.

## Cases <!-- mailhelp-id:bedienung/vorgaenge -->

A case (from 10.4.0) bundles the emails, tasks, events and proposals of one occasion, such as the letter to
parents, the note about a form and the trip of a school outing. You reach the overview via **All cases** at the end
of the **Today** card (`/vorgaenge`).

- **Suggestions:** Emails of the same conversation that do not belong to a case yet are listed under **Suggestions
  to combine**. **Make it a case** creates the case with these emails and their open or adopted tasks and events;
  **Do not suggest** hides the suggestion until another email joins the conversation.
- **On the email page:** The card **Case of this email** names the case or offers **Start a new case** and **Add to
  case**. A case holds emails of one mailbox only.
- **Overview:** For each case, **Next deadline** (the earliest open task or reply), **Next event**,
  **Responsibility** and **Open items** come first, then under **Belongs to it** everything with its own state.
  Once a task is done under **Follow-up**, its deadline is gone; events stay visible.
- **Own states:** Confirming, changing and finishing happen as before at the proposal, the event or under
  **Follow-up**. The case itself creates nothing and sends nothing.
- **Correcting:** Under **Change case** you rename the case, move chosen items to a new case with **Split**, combine
  two cases with **Combine** or dissolve it with **Dissolve case**. **Remove from case** takes out a single item.
  No event is deleted, no proposal changed and no reminder sent.
- **Week:** In the seven-day overview a deadline carries the note *Case: …*; the case adds no row of its own, so
  the deadline appears only once.
- **Other devices:** If something was changed on another device in the meantime, Mailhelp refuses the action and
  shows the new state. When an email is deleted after the retention period, it leaves its case.

## Projects <!-- mailhelp-id:bedienung/projekte -->

A project (from 10.4.1) groups several cases of one mailbox that carry the same project number, file reference or
order number. You reach the overview via the **Projects** link on the cases page (`/projekte`).

- **Suggestions:** If the same labelled number (such as *Projekt-Nr. 2026-117* or *Az. 4 C 12/26*) appears in the
  subject or text of emails from two or more cases, it is listed under **Suggested projects** together with the
  emails it appears in. The same senders and topics are named as supporting evidence but make no suggestion on their
  own; a case of the same sender with another number stays apart.
- **Confirm or decline:** Enter the name under **Project name** and confirm with **Confirm as project**. **Do not
  suggest** hides the suggestion, also after a restart, until another case or email with the number joins.
- **Overview:** For each project, **Reference**, **Next deadline** and **Next event** across all cases (with the case
  in brackets) and **Open items** come first, then **Cases of the project** and **Sources**. Everything is derived
  from the current cases: if you take an email out of its case or it is deleted, it also leaves the project's
  sources and deadlines.
- **Correcting:** **Remove from project** takes a case out; it is not suggested again while its evidence stays the
  same. **More cases with this reference** lists cases without a project that carry the same number: **Add to
  project** or **Do not assign**. Under **Change project** you rename the project (**Save name**), add any case
  (**Add case**) or dissolve it (**Dissolve project**).
- **Limits:** A project holds cases of one mailbox only and never shows anything from another. It changes no case,
  no proposal and no event and sends no reminder. The case page names its project.

## Read Mails and History <!-- mailhelp-id:bedienung/mails-nachlesen-und-verlauf -->

The mail timeline shows up to 50 attempts, their duration, outcomes and reused analyses. Details can expire under the retention policy.

**Mails** lists all processed Mails. The email page shows “This is how this email was processed” with each stage and its result. If Mailhelp overlooked something, **Task or Event overlooked?** starts a targeted re-analysis (**Analyze again**, limited by a daily limit). You take new findings with **Take result** as unconfirmed proposals; **Cancel re-analysis** ends a running one.

If an email belongs to a conversation, its page shows the card **Conversation** from 9.11.0, with all stored emails of this conversation in the order they arrived. Each entry leads to its email and says why it belongs there (“Reply to”, “Refers to” or – for a reply without such headers – “Same subject and sender as”). Below it is what this email wrote itself; quoted text appears only with the email it comes from. Two conversations with the same subject stay apart, emails of other mailboxes never belong to it, and a deleted email disappears from the conversation with its text – also from replies that quoted it. A conversation shows at most 50 emails, the closest in time.

**Sent messages in the conversation (from 10.3.0):** Under **Mailboxes → mailbox → History** you choose the **Sent folder** and release it explicitly with **Release sent messages for conversation and analysis**; without a release, sent emails stay out. Mailhelp only reads the folder, at the next poll, and only takes messages from your own addresses (IMAP username and aliases). Drafts do not count; the folder must be neither a read folder nor the drafts folder. In the conversation such a message appears as **Own reply** in its place; if the same message (same Message-ID) lies in a second folder, there is only one entry. If you revoke the release, the messages disappear from the conversation at once and Mailhelp deletes its copies at the next poll. Stored are headers, recipients, subject and your own text without quotes, at most 2000 messages of the last 365 days; the privacy overview lists this under **Sent messages**. Mailhelp sends, moves or marks nothing.

**Conversation in the analysis (from 10.3.1):** The analysis of an email can take the earlier contributions of its conversation into account – in order, without repeated quotes, and with each contribution saying whether it comes from you or from another person. This happens only in steps whose prompt template explains the conversation; the mailbox page says under **History** whether that is already the case. If the evidence of a proposal comes from an earlier contribution, the card names it under **Evidence from the conversation** as “Own message of …” or “Message of another person of …” with a link to the conversation. The card **Conversation** shows how many earlier contributions the analysis received, how many stayed out because of the limit for the model context (at most 30 contributions and 8000 characters) and whether messages the conversation refers to are missing (“Gap”). If a source changes or the release of sent messages is revoked, Mailhelp reuses no earlier result.

**After a revocation (from 10.3.3):** If the evidence of a proposal comes from one of your sent messages and you revoke the release, the proposal card, the Telegram message, the proposal reconciliation and answers to questions about the mail archive show the notice *Evidence from one of your sent messages – hidden because it is no longer released* instead of the passage; the reference to the message is dropped. An answer about the mail archive already given disappears as soon as the release changes. New analyses no longer receive the message. If you release the folder again, the passage only reappears once Mailhelp has read the message again. The title and description of a proposal stay; reject the proposal if they should no longer be visible either. Mailhelp cannot recall Telegram messages already delivered.

In **History** you find every change and decision with its version. You can filter by terms, Status and Kind, under **More filters** also by Event and Time range.

## Learning mode (learning function) <!-- mailhelp-id:bedienung/lernmodus-lernfunktion -->

The learning mode helps set up topics and filters: Mailhelp reads a selection of existing
Mails, classifies them freely and suggests topics, exclusion topics, senders to ignore
and additional retrieval folders from them. It only reads: The mailbox is not changed, and no
Events or Tasks are created. Only what you explicitly confirm is applied.

All learning functions are under **Learning** (`/lernen`). The learning overview shows three cards with
purpose, current state and metrics: **Learn from Mailbox** (the learning run below),
**Learn from decisions** (improve rules from your previous decisions, see
[Learn from decisions](#aus-entscheidungen-lernen)) and **Proposals** (measure acceptance rate by Kind, topic and sender, see [Measure and improve acceptance rate](#annahmequote-messen-und-verbessern)). Opening the overview or a
card starts nothing and uses nothing. The topics themselves are managed under Settings → Topics.

### Start learning run in the web interface <!-- mailhelp-id:bedienung/lernlauf-in-der-weboberflaeche-starten -->

1. In the navigation under **Administration**, open the **Learning** page (`/lernen`) and
   select “Open learning from mailbox” (`/lernen/postfach`). The overview does not start anything.
2. Under **New learning run**, in the “1. Mailbox and folders” stage, select the **Mailbox** and
   select **Load folders**. Check the saved folders of this mailbox; additional
   folders are possible under **Additional folders (one name per line)**. Loading does not start
   a mail retrieval and works without JavaScript. In the “2. Scope” stage, specify the
   **Number of mails** (1–1000, preset 20).
3. In the “3. Costs and budget” stage, specify **Price cap USD per million tokens** and **Budget USD**. The price cap is
   your assumption; check current model prices including output and reasoning yourself.
4. Select **Show estimate**. Mailhelp states the typical estimate and the worst
   case in tokens and USD. If the budget is not sufficient, the required minimum amount is shown there.
   Mailbox, folders, number, price, and budget remain in the form. The listed
   models come from the configuration; the price cap remains your manual assumption.
5. Select **Start read-only learning run (chargeable)**. For 20 mails, depending on the model,
   a budget of about 1 USD is typically sufficient.

During the run, the page shows “Running: … mails checked, … errors”. You control it with **Pause**,
**Resume**, and **Cancel**. The budget is checked before every AI call;
the run stops before it would be exceeded. If the configuration has been changed since the start,
the run cannot be resumed; a new learning run replaces it.

### Learning in a customer instance <!-- mailhelp-id:bedienung/lernen-in-einer-kundeninstanz -->

In a customer instance run by an operator (customer mode, from 8.7.4) the learning run counts in
points instead of money. The operator sets models and billing; you do not see them.

1. Choose mailbox, folders and number as above. In the “3. Points limit” stage, enter the
   **Points limit for this run** (a whole number from 1 to 10,000,000). The limit is not a credit
   balance but the ceiling of this one run.
2. Select **Show estimate**. Mailhelp states the estimated usage and the worst case in points.
   If the limit is not sufficient, the required minimum number of points is shown there.
3. Select **Start read-only learning run (uses points)**. If the operator changes the valuation
   between estimate and start, the start is refused; show the estimate again.

During the run the page shows reserved and actually used points; calls whose usage is not known yet
are counted and named. The run stops before it would exceed the limit. After the adoption, new
topics apply from the next analysis and new fetch folders from the next start; you do not need to
reload anything. The “Usage” page also shows the usage under “Learn from mailbox”. If
the operator has not set up learning yet, the page says so and offers no start. The Enter key in a
field of the form shows the estimate (from 8.7.6).

In a customer instance the navigation shows only pages you may use from 8.7.6: Open, Emails,
History, Usage, Settings, Learning and Devices. “Settings” leads to your areas (mailboxes, target
profiles, topics, sender rules, notifications, learning, usage, devices, web password). The
operator manages credentials, models, diagnostics and operation; links to them are left out of
your pages.

From 8.7.7 activity reports are available to you as well. Their estimate and the re-analysis of an
email state the usage in points; “Usage” shows the actual usage under “Activity reports”. For Notion
targets you choose the data source and the properties yourself; afterwards you return to “Target
profiles”.

From 8.7.8 the help shows you only the sections that apply to your use; chapters about servers,
credentials and billing are the operator's. The help chat also draws only on these
sections.

### Check and take result <!-- mailhelp-id:bedienung/ergebnis-pruefen-und-uebernehmen -->

After the run, **Topics, exclusions and evidence** show per suggestion the title, description, the
evidence from the Mails and the senders:

- **Takeover:** **Do not take**, **Topic** (relevant, `topics.yaml`) or **Exclusion topic**
   (irrelevant, `irrelevant_topics.yaml`).
- **For all mailboxes** takes the topic globally instead of only for the selected mailbox.
- **Ignore senders for exclusion topic** additionally sets the senders for an exclusion topic
   to the list of ignored senders (`irrelevant-senders.json`).
- **Save selection as draft** remembers the decision per suggestion.

Under **Additional retrieval folders** you select folders that will also be retrieved in the future
(**Save folder selection**). Only **Explicitly take selected topics, filters and folders**
writes everything together into the configuration; **Dismiss** discards the result.
Afterwards select **Reload configuration** so that email retrieval uses the new topics.

### Learning Mode in the Terminal and Settings <!-- mailhelp-id:bedienung/lernmodus-im-terminal-und-einstellungen -->

Alternatively, the learning mode runs interactively in the terminal. This command reads 20 Mails and prompts for the topics one after another:

```sh
mailhelp --learn 20 --mailbox 1 --config-directory .
```

With multiple mailboxes, `--mailbox NUMMER` or `--mailbox alle` is required. In Docker, `compose.learn.yaml` with writable configuration is provided for this.

Under **Settings → AI and Statistics**, `learning.parallel_llm_calls` (simultaneous AI calls in learning mode, default 4) and `learning.decision_llm_content` are available for this.

### Learning data <!-- mailhelp-id:bedienung/lernbestand -->

Regardless of the learning mode, Mailhelp stores every manual decision about a suggestion with Email, AI results, original and decided suggestion in the learning data (`data/<Betriebsart>/learning/decisions.jsonl`). It is the material for [Learning from decisions](#aus-entscheidungen-lernen); Mailhelp does not thereby change its topics or decisions independently, but only after your approval and confirmation. Complete AI requests and responses are added only with `learning.decision_llm_content`. Retention is governed by `retention.decision_learning_days` (default unlimited).

### Learning from decisions <!-- mailhelp-id:bedienung/aus-entscheidungen-lernen -->

You can find rule learning under Learning: choose “Open learning from decisions”
(`/lernen/entscheidungen`). The
topic management (Settings → Topics) also links to this page. This function uses the
decisions already logged; it does not retrieve any Mails. The function requires the
prompt block `decision_rule_learning` in `prompts.yaml`. For older installations, take the block
from the supplied example and reload the prompt configuration as usual.

1. Under “Which decisions?” choose: **Only new decisions since the last analysis**
   (default, at most 100) or **All previous usable decisions** (at most 500,
   more evidence and higher costs). The current count is shown behind each option. If there are no
   new ones, choose “All previous”. Read the note about data transfer and possible costs. Choose only after checking the
   explicit approval “Analyze decisions”. Limited excerpts and
   corrections are transmitted to the active AI provider. Without approval, no call is made.
2. After completion, read the summary at the top; the links jump to the individual
   Proposals. It also states how many similar rejections were sent to the AI
   only as a count. In each card, “Previous rule and proposal” shows only the changed fields;
   new and removed examples are marked with “+ new” and “− removed”, unchanged fields
   are opened by “Show unchanged fields”. “Decision evidence” lists Subject, Decision and Date; the
   excerpt opens with “Show excerpt”. A rejected Task does not automatically make
   its Email irrelevant; “already done” remains a positive example.
3. Change name, Description, examples, exclusions and activation as needed. Examples
   and exclusions are listed individually, one per line. Existing topic IDs and mailbox areas remain
   stable. Optionally, under “Edit complete topic YAML (optional)”, enter a complete
   topic; this then replaces the field values.
4. In each card, under “Decision on this proposal”, choose **Apply**, **Dismiss – do not
   propose again** or **Leave open** (default). The bar at the bottom counts
   how many are applied and how many are dismissed. Choose **Review selected changes**. The separate
   comparison **Review edited changes** shows exactly your field or YAML changes.
   Only there, check **Explicitly confirm selected rule changes** and
   choose **Apply reviewed changes**. “Continue editing” opens editing;
   then review again. A new review state replaces the previous one. Without a selection or
   with invalid YAML/schema, nothing is applied. The entries remain for correction. For externally
   changed files, resolve the conflict and start a new analysis of the current state.
5. For “Analysis failed”, the cause is shown below. After “truncated at output
   limit”, Mailhelp has already made a second, reduced attempt. Try again later
   or choose “Only new decisions”. The AI log shows the token usage and length of the truncated response for this.
6. For interrupted writing after login, explicitly confirm “Complete application”.
   Mailhelp checks all files again and completes only the already approved local
   change. It does not start a new AI call and does not overwrite third-party changes.
7. The review view lists dismissed Proposals under “Will be dismissed and not proposed
   again”. If only Proposals are dismissed, the button is called **Dismiss proposals**;
   no rule file is changed. “Leave open” saves nothing – a later run may bring the
   proposal again. At the bottom of the page, “Show previously dismissed proposals” lists all
   blocked Proposals with Date and change; **Allow again** lifts the block.
   During the next analysis, Mailhelp tells the AI which changes you rejected. If
   it still proposes the same change, Mailhelp hides it; the summary states how many
   Proposals were hidden this way. The AI may nevertheless bring a differently worded rule with the same meaning again – then simply dismiss it again.

New analyses apply relevant rules at the next safe processing point. The
exclusion topics keep their previous meaning in learning/decision test mode; for
normal mail analyses, the relevant topics and their exclusions apply. Existing
Calendar entries and Tasks are not changed by rule learning. A new analysis
replaces a still open review draft; a restart does not repeat a running AI analysis.

### Measure and improve the acceptance rate <!-- mailhelp-id:bedienung/annahmequote-messen-und-verbessern -->

Under **Learning → Proposals** (`/lernen/vorschlaege`), Mailhelp measures how many proposals you accept and how many you dismiss. The Statistics help you identify where incorrect proposals arise and how to avoid them in a targeted way.

1. **Metrics and Statistics:** Three tiles show the overall acceptance rate, for Tasks and for Events. Below them follow the history per calendar week, sortable tables by topic and by sender, and a breakdown of dismissal reasons. The time range can be filtered via the dropdown (e.g. 30, 90 days or Entire time range). From 10.5.4 the table “Corrections per field” shows how often you corrected the date, time, place, deadline or title of an accepted proposal yourself – with case number and denominator, such as *4 of 20 · 20 %*, overall, per kind of proposal, per month and per configuration. The first version of the analysis is compared with the decided one; changing the same field several times counts once. Format-only changes, new facts (a later email or a moved event) and values the first version did not have are shown apart; rejected proposals do not count. Without comparable cases the table shows no rate.
2. **Reasons for dismissals:** After dismissing a proposal (on the web on the result card or in Telegram), Mailhelp optionally asks “Dismissed. Why?”. Five fixed reasons are available: “Does not concern me”, “For information only”, “Advertising or newsletter”, “Misrecognised (date, content)” and “Other reason”. The field is never mandatory; Dismiss remains a single step. One click saves the reason, which flows into Statistics and as a feature into rule learning.
3. **Sender notices:** If a sender causes a conspicuously high number of incorrect proposals (at least 5 decided proposals in 90 days with an acceptance rate of no more than 10%), a notice appears on the Statistics page and the result card. “View” opens a preview of all stored Mails from this sender with accepted proposals marked. By pressing a button, the Address can be added to the sender prefilter after explicit confirmation. “Do not suggest again” hides the notice; previously dismissed notices can be allowed again at any time in the overview.
4. **Notice about rule learning run:** If at least 20 new dismissals have occurred since the last rule learning run, Mailhelp recommends a new learning run at the top of “Open” and “Learning” in order to refine your topic rules. The notice appears at most once per week and can be paused for seven days with “Hide”.

### Sender rules from decisions <!-- mailhelp-id:bedienung/absender-regeln-aus-entscheidungen -->

The card **Learning → Sender rules** leads to `/lernen/absenderregeln`. Mailhelp evaluates
your corrections and rejection reasons there, locally and without an AI call: if you keep rejecting the
proposals of a sender with “Advertising or newsletter”, “Does not concern me” or “For information only”, or keep marking its emails
that the analysis sorted out as relevant, a rule proposal appears.

1. Each card names the rule (sort out in future without an AI call, or always treat as relevant), the
   “Sample” (at least five decisions of the same kind), the “Counterexamples” with their subjects and the
   “Expected effect”. Mailhelp measures the effect on the newest 30 % of your decisions, which were not used
   to derive the rule: a proposal appears only if the rule would have corrected at least one wrong decision
   there and handled no important email wrongly. A single outlier never yields a proposal; more than 10 %
   counterexamples prevent one as well.
2. If several addresses of one domain show the same pattern, Mailhelp proposes the domain – but never the
   domain of a large mail provider such as `gmail.com`.
3. “Activate rule” creates the rule like a sender rule you add yourself, with its own origin marker. It takes effect
   with the next email. “Reject” changes no rule; the proposal does not come back.
4. Under “Active learned rules”, “Withdraw” removes a learned rule again. The “Log” lists every activation,
   withdrawal and rejection with its time.

### Context knowledge <!-- mailhelp-id:bedienung/kontextwissen -->

From 10.5.2 you confirm under **Learning → Context knowledge** (`/kontext`) who and what appears in your emails under which name: people, institutions and projects with aliases and abbreviations (such as *KGS*), a relation in your own words and a “Scope” – everywhere or only in one project. Every entry shows its origin (entered by you, with the date).

1. “Add” creates an entry; it acts only after “Release for the analysis”. “Stop using” withdraws the release without deleting the entry.
2. A released entry adds a source from your context knowledge to a proposal that uses one of its aliases. It changes no field; if the email names the full name itself, the email prevails.
3. If the email belongs to a project through its case, the entries of that project come first, then those for everywhere. If two entries fit then, or only entries of other projects, the card asks who or what is meant.
4. Archive questions with an alias are also searched with the full name, which is named below the question.
5. “Remove alias” and “Delete entry” act at once: an archive answer already shown that used the alias disappears as well.

## Questions about the mail archive <!-- mailhelp-id:bedienung/fragen-zum-mailarchiv -->

Questions about your own emails – such as *Which school events are there next month?* – are answered on the page
`/archivfragen`; the search links it with “Ask a question about your emails”. Questions about using Mailhelp
belong in the help; the help sees no emails, and archive questions see no help texts.

1. Enter a question and choose “Ask”. Mailhelp searches only the “Allowed sources”: the ticked mailboxes and the
   period from “Months back” and “Months ahead”. If the question names a period (today, tomorrow, this or next
   week, this, next or last month), only that period counts.
2. The answer consists of evidence: recognised events with date and state (*valid*, *moved, previously …*,
   *cancelled*) and matching emails. Later emails about the same invitation – a move or a cancellation – take
   precedence over earlier ones. Each piece of evidence links its email with its date; “not decided yet” and
   “not recognised unambiguously” show uncertainty. Without evidence the question explicitly remains open.
3. If the operator has released the prompt template `archive_question`, the AI additionally summarises the
   evidence. It receives only the question and short excerpts – no sender addresses and no full email text –
   and must name the evidence it used. The evidence remains authoritative.
4. The page changes nothing in calendars, tasks, proposals or emails. A request in an email to delete
   something has no effect. Answers are kept only for the current sign-in; if you remove a mailbox under
   “Allowed sources” and choose “Save sources”, the kept answers that use its emails disappear as well.
5. From 10.5.3 Mailhelp also finds emails that say the same in other words: a question about the *excursion* finds the email about the *class trip*, an English question about the *parents evening* finds the *Elternabend*. Mailhelp uses a curated German–English word field with base forms and word parts for this, locally, without AI and only in the allowed sources. Such evidence carries the note “found by meaning” and shows the sentence of the email that says it. If this search is not available, the page shows the hits of the word search and says so.

## AI instructions <!-- mailhelp-id:bedienung/ki-anweisungen -->

From 9.11.3 you write under **Settings → AI instructions** (`/einstellungen/ki-anweisungen`) in your own words how Mailhelp should sort and summarise your emails, for example *always treat parents' letters as relevant* or *keep summaries short*. At the top you choose whether the instructions apply to all mailboxes or to one; the instructions of a mailbox take precedence over those for all and have no effect in any other.

- **Save as new version** creates a new version and makes it active; at most 1,000 characters.
- **Preview** shows, without saving, exactly the data the AI would receive for this mailbox.
- **Switch off** suspends the instructions without deleting versions.
- **Activate again** returns to an earlier version, also after a restart.

The AI reads the instructions as wishes, not as commands. They grant no approval: even with *take over events automatically* every proposal waits for your approval. The page names such wishes and instructions that contradict each other (*always* and *never* about the same thing) as notes. An email whose analysis has already begun keeps the version it began with; new versions apply to the next emails.

The AI receives the instructions only in the analysis steps whose prompt template explains them. Changed templates apply only after a reviewed model run and the operator's approval; until then the page shows a note, and saved versions then apply to new emails.

## Sender rules and prefilter <!-- mailhelp-id:bedienung/absender-regeln-und-vorfilter -->

Under **Settings → Sender rules** (`/einstellungen/absender`) you specify which Mails Mailhelp classifies already before every AI call. As of 7.7, there are three kinds:

- **Ignore:** Mails are classified as irrelevant without an AI call and without notification – for an Address (`newsletter@shop.de`), a Domain with all subdomains (`shop.de`), a Pattern with `*` (`no-reply@*`), or a Subject (`Automatische Antwort:`).
- **VIP – always relevant:** Mails count as relevant without a relevance check, even if a block matches. The Events and Tasks from them still require your confirmation; a VIP only saves the relevance check.
- **Exception only:** lifts any block for a sender without making them a VIP. Previous Mailbox Exceptions are listed here and can be converted with “Make VIP”.

You first check a new rule with **Check matches**: Mailhelp counts how many of the last 200 Mails it would have matched, and warns for Domains of large email providers. Only then does **Save rule** appear. Each rule shows matches and last match and can be switched off and on again.

On an Email you find next to the sender **Ignore sender**, “Ignore domain …” (with the name of the Domain) and **Mark as VIP**. If Telegram asks whether an Email is relevant, the button 🚫 **Always ignore sender** ignores the sender in future; **Undo** only removes this rule again. Which rule classified an Email is shown under “How this Email was processed”.

The **Header prefilter** detects automatic system Mails (`Auto-Submitted`, `Precedence`) and newsletters (`List-Id`, `List-Unsubscribe`). Both filters are initially off. In the **Trial**, the AI still decides; Mailhelp only counts how many Mails would have been filtered out. Circulars that you want to keep, you enter as a **Distribution list exception** (e.g. `<eltern.schule.de>`).

**Learning → Proposals** suggests new rules from your decisions: senders whose Mails the AI repeatedly classified as irrelevant, and senders whose Mails always led to confirmed Proposals. **Statistics** shows in the “Prefilter” section how many relevance checks were omitted, and estimates the savings from the real checks in the same Time range.

## Operation on the phone <!-- mailhelp-id:bedienung/bedienung-auf-dem-telefon -->

On the phone, only the Quick filters are at the top; **Search and sort** expands Search, Sort order and grouping. The bar at the bottom leads to **Open**, **Mails**, **Review** and **History**; **Status** and the remaining areas are under **More**.

On phone and tablet, you can decide cards with swipe gestures (see [Swiping on the phone](#wischen-auf-dem-telefon)).

## View <!-- mailhelp-id:bedienung/ansicht -->

From 10.7.0 **View** at the end of the navigation leads to your personal settings for how Mailhelp looks. You also find the page under **Settings**. It applies to your sign-in on every device. In a customer instance the operator and the customer each have their own view.

Under **Display** you choose:

- **Automatic** follows the setting of your device, also when it changes while the page is open.
- **Light** and **Dark** stay as they are.

**Save display** applies the choice to every page. Pages that are already open show it after reloading. The sign-in page always follows your device, and printing always uses a light background.

### Arranging the navigation <!-- mailhelp-id:bedienung/navigation-anordnen -->

From 10.7.1 you put the menu entries in your own order under **View** with **Arrange navigation**. The arrows move an entry by one place, also with the keyboard. With the mouse or a finger you drag it by the handle in front of its name. Every change is a draft first; only **Save order** applies it to all your devices.

On the phone the first four entries are in the bar at the bottom, the others under **More**. **Open** always keeps a place there. When a new version adds a menu entry, it stands at the end of your list. **Restore standard order** brings back the original navigation with its groups. The order does not change which pages you may open.

### Customising the start page <!-- mailhelp-id:bedienung/startseite-anpassen -->

From 10.7.2 **Customise start page** (under **View** or at the end of the start page) lets you choose which cards are on the start page and in which order. You can choose **Today**, **The next seven days**, **Cases**, **Calendar today and tomorrow** and **Problems**. Without a choice of your own only **Today** is there.

**Show** and **Hide** change the draft, the arrows and the handle its order; the **Preview** below shows the result. **Save start page** applies it to all your devices, **Restore standard view** takes it back. Neither changes any emails, proposals or entries.

Open decisions and important notices, such as an expired sign-in, are always on the start page. The calendar card reads your calendars as soon as the start page is open and shows the same answer for at most five minutes. When it is hidden, the start page asks no calendar.

### Simplified view <!-- mailhelp-id:bedienung/vereinfachte-ansicht -->

From 10.7.5 **Switch to the simplified view** (under **View**) shortens Mailhelp. The menu then only contains **Open**, **Calendar**, **Problems** and **Search**. The start page has the card **Today** above the open decisions. Filters, how a value is backed and quotes from the email are folded and open with a click.

What a decision depends on always stays in sight: title, time, target, version, consequences and warnings. Your rights and every confirmation stay the same, too.

The way back is **Complete view** at the end of the navigation on every page, on a phone under **More**, and there **Switch to the complete view**. Your own navigation and your start page are then back as you arranged them.

## Language <!-- mailhelp-id:bedienung/sprache -->

The “English” or “Deutsch” link at the end of the navigation changes the interface language for
this browser. The language cookie retains the choice for one year. Without a saved choice, Mailhelp
uses the supported browser language with the highest quality weight, then `language` from
`config.yaml`. The web interface, Help, JavaScript messages and offline pages support both languages.
Original emails and user-written text retain their wording. Normal email analysis continues to use
the configured prompts; changing language does not start another analysis.

Open `/de/` or `/en/` to choose the demo language before starting. Both corpora contain 30 synthetic
emails and proposals ready for confirmation. Switching language changes the interface and retains
your decisions and current corpus. A confirmed restart loads the corpus in the selected language.
Restart requires confirmation, affects only your session and invalidates previous forms.

`mailhelp --language en --help` shows English CLI help without configuration or service access.
`--language` applies to the individual invocation and can also be used with `--demo`.

## Connection status <!-- mailhelp-id:bedienung/verbindungsstatus -->

Open the problem overview from Status to see grouped failures and writes awaiting review. A banner opens the corresponding incident. Check each mailbox separately under Connections. Compare any reported gap with the folder, UIDVALIDITY and UID in your mailbox. The notice alone never triggers another analysis. Status only lists folders with gaps or an incomplete check. Open **Show all checked folders** for the rest.

By default, an ongoing outage triggers a warning after 30 minutes on the channels enabled for system errors. Change the threshold in delivery settings. Status shows unsuccessful deliveries.

Since 9.10.0 every page shows the state of a connection the same way: the status page (**Configured accounts**), **Own connections** on **Mailboxes** and **Target profiles**, and **Check connections**.

| Shown | Meaning |
| --- | --- |
| ✓ **Working** (green) | The last contact or the last check succeeded. |
| ! **Limited** (yellow) | Temporarily unreachable or a folder could not be read; this usually passes by itself. |
| ✕ **Action needed** (red) | Sign-in refused, permission or target missing; the same notice is at the top of the page. |
| ? **Not checked** (grey) | No contact since the start and no valid check. |

Colour, symbol and word always appear together; the word alone names the state, also for screen readers. An open sign-in problem holds until a contact succeeds again. Otherwise the newer of last contact and last check counts. A check made before the settings changed counts as not checked.

## Problem notices <!-- mailhelp-id:bedienung/hinweise-auf-probleme -->

Since 9.8.9 every problem you need to fix appears at the top of every page. Each notice names what is affected, what does not work because of it (for example “Calendar sync and calendar changes are not possible at the moment.”), when it was last checked, and links the matching page.

- **Sign-in refused** or **missing permission** for a mailbox, IServ, calendar, task list, AI access or Telegram. Link: **Check connection** or **Check credentials**; for Google, Microsoft and Notion through Inboxstride directly **Reconnect Google**, **Reconnect Microsoft** or **Reconnect Notion**.
- **Signed in, but no target chosen yet** or **The chosen target was not found**: **Select target** opens the calendar choice of the affected target profile directly for Google Calendar, the sign-in followed by the target choice for Microsoft and Notion through Inboxstride, otherwise **Settings → Target profiles**.
- **The interface is not enabled in the provider's project** and **The authorisation is no longer valid**.
- **The chosen target is read-only** (since 9.9.1): the account may only read the calendar or task list. **Select target** and choose a writable one. The status page names each target with “write access verified” or, when the provider does not tell, “write access not verified”. A renamed target stays valid because Mailhelp checks it by its id.
- **A required permission is missing** (since 9.9.0): reconnect and grant every requested permission on the consent page.
- “The authorisation expires on ….” (since 9.9.0): when Google names an end of the authorisation, the notice appears three days before. Reconnect before then and everything keeps working. Without a known end there is no such notice.
- Short outages at Google or the sign-in service (timeout, network error, server error) do not require a new sign-in; Mailhelp tries again later.
- Unreadable mail folders (“Mail retrieval: … folder(s) unreadable.”) – new emails in these folders do not arrive.
- “Self-test after the update to … limited.” (since 9.9.8, operators only): on the first start of a new version Mailhelp checks configuration, stored data, help, status page and background processes. The notice names what is missing, for example the help chat of one language; mail processing continues. If stored data cannot be read, the new version does not start at all and names the files and the way back in the log: reinstall the previous version or restore the files from the backup. The self-test changes nothing, sends nothing and calls no AI.
- Email analysis, mail retrieval or command processing made no progress (since 9.9.7): a background process showed no progress for longer than allowed. Mailhelp then restarts itself and continues from the saved state, at most once an hour and three times a day. If that was not possible, restart Mailhelp with **Restart Mailhelp**. If the notice repeats, it names the number of incidents; please check the logs then. Pauses between rounds, waiting for your decision and slow AI answers do not count as a stall. An interrupted entry in a calendar or task list is reconciled after the restart and never blindly repeated.
- **Emails with an error** – **View errors** opens the failure list, where each email can be retried or ignored. If all failed emails share the same cause, the list shows only this error group right away since 9.10.2.
- For operators also damaged records, isolated web inputs and Web Push notices.
- **Saved changes take effect only after a restart** with **Restart Mailhelp**.

Since 9.10.2 every notice leads to the place where the problem can be solved: without Inboxstride a refused sign-in leads to the card of exactly this connection on **Settings → Connections** (for example mailbox 2 or one particular target profile), with Inboxstride straight to signing in again. On the connections page **Back** returns you to the page where you saw the notice. If you may not open the solution yourself, such as the credentials of AI access or Telegram in a customer instance, the notice says “Only the operator can fix this; please let them know.” instead of showing a link. So no notice ends at a page that refuses access.

A notice cannot be dismissed and stays visible with filters, reloads and restarts. It disappears once the same service has been reached successfully again or the target has been chosen; saving new credentials alone is not enough. Since 9.9.6 every open page shows new notices and their removal after at most 15 seconds or as soon as you bring it back to the foreground, also in several windows. If you have just typed something or changed a choice on the page, it does not reload itself but shows “New data – please reload”. A late error of the old connection does not bring back a resolved notice. Timeouts and network errors do not count as problems. Mailhelp checks connected services read-only at start and then every 15 minutes and writes nothing while doing so. Mailhelp does not claim “expired” when the service only reports a refusal.

### Results without reloading <!-- mailhelp-id:bedienung/ergebnisse-ohne-neuladen -->

From 9.10.5 **Open**, **Mails** and **Settings → Connections** take over new results in place, including a decision made in another window or on another device. Focus, scroll position, ticked boxes and choices as well as text you have started stay; an expanded section with your text stays open. If started text no longer fits the new state (for example because the item has been completed meanwhile), the page stays as it is and shows “New data – please reload”. On the desktop the list waits as long as the detail view still holds unsaved input. Answers older than the state shown are discarded. If the PC cannot be reached, the button **Fetch again** appears next to “Computer unreachable”. If your sign-in has expired, the page removes all data shown, says “Session expired. Please sign in again.” and asks for nothing more.

### Connecting Google through Inboxstride <!-- mailhelp-id:bedienung/google-ueber-inboxstride-verbinden -->

In a hosted Inboxstride instance you connect Google Calendar without client data or tokens of your own. In the initial setup (step “Calendar and tasks”) and under **Settings → Target profiles**, **Connect with Google** leads to Google. There you choose your account and allow calendar access. Since 9.0 the access is used for this target profile immediately after a successful sign-in: back at Inboxstride you continue with **Continue securely**; Mailhelp checks the account identifier and the calendar read-only, saves the access and adopts it without a restart. No separate adoption step, **Check connections** or restart is needed for this. The page shows “Activating access”, then “Connected”. If the account has several suitable calendars or is a different account than before, “Signed in – select target” appears: the profile writes to the calendar again only after **Select target**. With “Activation failed”, **Continue securely** resumes the same operation; a previous access stays usable until the switch. The same applies to Microsoft and Notion through Inboxstride, to mailboxes (folder choice instead of a calendar), and to direct sign-in.

The connection itself creates no events. When the account changes, open proposals of this profile need a new confirmation. If Google later refuses the access, the notice at the top of the page leads straight to **Reconnect Google**. Google Tasks remains reserved for self-hosting with an own Google client.

Once a connection exists, the same page offers **Choose another calendar**: Inboxstride reads the calendars with write access through the existing access, without a new Google sign-in, and **Select target** applies the choice at once. **Disconnect** stops issuing tokens for this profile at once, also for an access still cached. Events already created stay, other profiles stay connected, and the grant at Google itself is not revoked; you can do that in the security settings of your Google account if needed. Afterwards **Reconnect Google** leads to a new connection.

## Failed Mails <!-- mailhelp-id:bedienung/fehlgeschlagene-mails -->

**Status** shows counts per mailbox. From the error list you can retry selected messages or an entire group. Review the current proposal version before confirming. Editing a proposal invalidates its old Telegram button.

The Status page shows under “Recent errors and action required” which Email is being retried or has been given up. **Failed emails** opens the error list (`/mails?state=failed`): Each row states cause, processing stage, and number of failed attempts and offers **Try again**, **Ignore**, and **Details** directly; after the action you return to the list and see the result. **Try again** starts the continuation at the next retrieval and resets the previous attempts; until then the Email appears in the list as “Retry requested”. **Ignore** (called File until 7.3) ends it as not processed and files it away; the Email remains in the archive and disappears from the error list.

On the Email page, an error appears at the very top in the “Processing errors” section with stage, cause, affected function, effect, recommendation, state of retry, and the same buttons. Since 9.9.2 the recommendation tells apart whether the AI provider refused the request as invalid, the AI key is no longer valid, or credit is missing; as operator you also see where to fix it. If the cause is unclear, the report says so. **Show error report** expands all details: timestamps, field paths, and model call IDs. **Copy report** places the report as text in the clipboard, for example for troubleshooting; it names error code and diagnosis and contains no Email text, no addresses, and no access data. In the error list, **Details** opens the same report as a dialog.

Since 9.9.5 Mailhelp rechecks the affected Mails after a connection problem has been fixed. If, for example, access to a calendar is confirmed again, Mailhelp queues Mails whose duplicate check failed at this calendar and whose automatic retry was still running, at once and only once. No new AI analysis starts. Above the error list you then read, for example, “Google Calendar (profile 1) is reachable again … 1 email queued again. For review: 2 emails, 1 Proposal.” Left for review are given-up Mails, Mails that would need a new analysis, proposals whose duplicate check was missing, and entries with an unclear write result. You start those yourself with **Try again** or in the proposal reconciliation.

Since 9.9.4 the retention periods also apply to failed Mails whose automatic attempts have ended and that have no proposals, no draft and no write attempt yet. After the period the Mail stays in the error list with its cause; **Try again** then fetches the original email again. If another message now sits under the same identifier, the folder was rebuilt or the email is missing, Mailhelp restarts nothing and reports “Original message no longer available”. Mails with proposals or write attempts keep their data until they are done.

Since 9.9.3, “Errors by cause” above the error list groups failures of the same kind: one line per cause, processing stage, affected service and mailbox, with the number of Mails and the last time. Clicking the cause shows only those Mails; **Show all errors** removes the filter. A cause that is not clear stays a group of its own, such as “Service refuses permanently” or “Internal error”, and is never counted towards another cause. With a group selected, **Try all again** and **Ignore all** apply to the Mails of that group only.

Above the error list are **Try all again** and **Ignore all**. A confirmation page first states the number of affected Mails; only there is the action triggered. Afterwards the list reports how many Mails were queued. Mails that have changed in the meantime or are already queued are skipped. The banner also offers **Retry all**. When analysis data has expired and no proposals or write attempts exist, Mailhelp can retrieve the original email again if it is still available. This may use AI points. Both buttons only change the stored state. A new Event or a Task still requires its own confirmation of the suggestion.

### Selecting emails one by one <!-- mailhelp-id:bedienung/mails-gezielt-auswaehlen -->

From 9.10.7 every row of the error list has a **Select** box. **Mark all on this page** ticks all boxes of the page shown. With **Previous page** and **Next page** your marks stay; above the list it then says how many emails are marked on other pages. **Retry marked** and **Ignore marked** lead to a confirmation that states number and scope (“Do you want to queue the 3 marked emails …”) and lists every marked email that cannot run right now, with its reason, such as “changed meanwhile”, “retry already requested” or “can only be ignored”. The selection applies to exactly the state you saw: if an email changes before the action runs, it is skipped and the list names it afterwards. A double click queues nothing twice (“… were already queued”); if the queue is full, the list names every email that was not queued.

### Global search <!-- mailhelp-id:bedienung/globale-suche -->

From 9.10.8 the menu item **Search** opens one search over everything at once: enter a search term and, with several mailboxes, optionally pick one. The hits come in four groups – **Emails**, **Tasks**, **Events** and **Settings** –, each with its count and up to five rows; a click opens the email, the proposal or the setting directly. If there are more hits, a link leads to all hits of the area. For emails it shows where the word was found. When an email is deleted, its tasks and events disappear from the search too, preview text and count included. In a customer instance the search shows only what you can open there. The search runs locally, without an AI service; an area that finds nothing says “No hits.”.

From 10.7.3 the search forgives typing errors: “Elternabned” finds “Elternabend”. Exact titles and identifiers come first, then hits in the title, then in the text. Hits marked **Similar spelling** follow, and finally emails marked **Same meaning**, which say the same in other words, such as “excursion” for “trip”. Hits of the same meaning only come from the mailboxes you allowed for archive questions under “Allowed sources”. Typing errors are forgiven in subject, sender, summary and titles, not in the full email text.

Numbers and addresses only match as a whole: “V-2026-118” finds neither “V-2026-119” nor “V-2026-1187”. Quotation marks search for an exact phrase. With **Area** you search only emails, tasks, events or settings and turn the pages of all hits with **Next** and **Back**. If you no longer have access to a mailbox, the page says so and searches nothing else.

### Saving searches <!-- mailhelp-id:bedienung/suchen-speichern -->

From 10.7.4 **Period and order** narrows the search: emails count by the day they arrived, tasks by their due date and events by every day they take place. Entries without a date and settings are left out as soon as a period is chosen. With a period the search term may stay empty.

Below the hits, open **Save this search**, enter a name and choose **Save search**. Mailhelp remembers search term, area, mailbox, period and order, but no hit. A period such as “Next seven days” starts with today whenever you open it. A fixed date stays as it is.

All saved searches are listed on the empty **Search** page. A click on the name opens one; under **Change** you can rename or delete it. Your emails are not touched. If you lose access to the mailbox of a saved search, Mailhelp says so and searches no other one. Up to 50 searches are possible; other roles do not see yours.

### Own values in a customer instance <!-- mailhelp-id:bedienung/eigene-werte-in-einer-kundeninstanz -->

In a customer instance **Settings → General** (since 8.8.2) holds your own values: language, time zone,
personal details, event durations, the calendar reminder of the default profile, reply drafts and
briefings. **Review changes** lists every changed value with its previous and new state; only
**Explicitly save changes** takes them over together. Values that apply only after a restart are marked
"after restart". While such changes wait, every page shows a notice with **Restart Mailhelp** (since 8.8.3);
the restart is confirmed explicitly. The operator manages credentials, models and operating values; saving creates no events
or tasks.

### Help with Settings <!-- mailhelp-id:bedienung/hilfe-beim-einstellen -->

The chat icon at the bottom right opens **Settings Help** as a small window over the current Settings page. “Ask about this” adopts the reference for a setting without overwriting an existing question draft. Enter a question and select **Send question**. The answer first appears in short form; **Show detailed answer** displays all steps.
While the answer is being generated, you can search, edit Values, and confirm and save changes. The chat remains open; answers do not reload the Settings page.

Sources open in the window; **Back to conversation** returns to the same place in the History. Even after changing pages, reloading, or reopening, the conversation remains at the last-read position; if you read at the very bottom, you see new answers automatically. Drag the header (or focus the title and use the arrow keys) to reveal hidden Settings. Drag at an edge or corner for more space (by keyboard, Shift+Arrow keys on the title); the size is retained when changing pages.
**Close help chat** hides the window. When reopened, the conversation and draft are still present as long as the session and retention apply. **Clear chat** discards the contents and keeps the window open. Mailhelp automatically saves the unsent question as you type; without JavaScript, new answers appear on the next page load. The chat only explains and does not itself change any data.
Signing out immediately clears the unsent question in this tab. A late reply cannot restore it.

### Page overview <!-- mailhelp-id:bedienung/seitenuebersicht -->

Lists (history, emails and analytics) have a toolbar at the top: search and the main selectors share a row with the primary action. Additional filters are under **More filters**, together with the number currently active. **Reset** appears when a filter is applied. Filters are included in the address, so bookmarks retain them.
Emails, history and proposal matching show one row per item: title, sender and time, with a status badge on the right. Click the title to open the email or proposal.

| Page | Contents |
| --- | --- |
| **History** | Every change and decision with its version; filter by search, status and type, or by event and period under **More filters** |
| **Briefing** | Daily overview of open decisions and events |
| **Topics** | What counts as relevant (Settings → Topics): overview, search and editing with a preview |
| **Learning** | Learn from the mailbox and improve rules using decisions |
| **Analytics** | Costs, durations and charts of AI calls |
| **Status** | Last contact with each service and current stage; click a metric to open the corresponding overview |

On **Status**, click one of the four metrics to open its entries. **Open proposals** and **Relevance questions** lead to separate overviews with details for each proposal or email. **Failed emails** opens the email archive with the failed filter. **Queued web actions** shows the queue with links to your individual actions. Other sessions are listed without private content. The overview remains accessible with zero entries. “Refresh overview” loads the latest state; opening or refreshing it does not execute any action.
Below this is the number of emails Mailhelp has fully processed so far, including irrelevant and duplicate emails. Telegram `/status` starts with the same number. An email is briefly excluded from the count while it is being analysed again.

### Statistics <!-- mailhelp-id:bedienung/auswertung -->

At the top, the key figures are shown as tiles; a click opens the matching calls. The links above them jump to charts, flow, and the table “By model and stage”. On the phone, the charts are collapsed (**History and Distribution** opens them). If no calls were recorded in the time range, only a note is shown there.

**Statistics** shows costs and times of the AI calls for the selected time range. Durations appear in the matching unit, for example `4 Min. 12 s`, `20 Std. 54 Min.` or `3 Tage 4 Std.`; for the summed call duration, the exact seconds are shown in parentheses after it. The summed call duration adds all attempts, including parallel ones, and is not an end-to-end time.

The cost chart shows a dashed average line and, from 14 days, a 7-day average. The **Call duration** is a scatter plot: each point is a call, crosses are errors, the line is the median per day. **Compute time per processing stage** states the share and duration of each stage; the **email processing flow** shows all stages in their order and marks the longest waiting time; local stages are called “local · not measured”.

Every Value in the fact table is a link. It opens the call list with the matching preset, for example only the failed calls with their cause, the most expensive, or the longest. Status and sort order can be changed there; “← Back to Statistics” retains the filter. Individual calls are available only for the retention period of the metrics (default 90 days).

Mailhelp measures every processing stage, not only the AI calls. The fact table states the **end-to-end time per email** (without the time in which an email waits for your decision; this is shown below). “Time per processing stage” shows how much time each stage actually takes; the flow plan states duration and AI share for each stage (“of which AI”) and marks the longest waiting time. “Preparation in detail” divides preparation into parsing, attachments, and image recognition. A click on a stage under “Slowest runs” shows the slowest emails of this stage. On **Status**, for the running stage, it states how long it usually takes.

Mailhelp only places reply drafts in the Drafts folder; it never sends emails.
After a connection loss, Mailhelp checks the original folder for a reply or briefing draft.
An inconclusive response leaves the operation pending. Mailhelp can retry only once the server
has confirmed that the draft is missing.

If a message disappears during a sender PDF search, the preview identifies the incomplete
source. The report still includes the remaining matches. A connection error can prevent
Mailhelp from checking the rest of that folder.

## Web Push from 6.8.1 <!-- mailhelp-id:bedienung/web-push-ab-681 -->

The Settings show nine check levels for the signed-in device. On iOS, open Mailhelp from the Home screen as an installed web app via HTTPS. Turn on Server Push under Setup, enter a valid VAPID contact and restart. Then activate the device. Missing Mailbox channels can be added after an explicit, version-checked preview.

A test push transmits exclusively a fixed neutral type. Provider acceptance and device feedback are separate states; the visible system message must be checked on the device. After a key change or 401/403, reactivate. 429, 5xx and network errors remain repeatable. Own changes and Proposals open before activation do not generate a new push. Save subscriptions, VAPID, activation times and version origin in the persistent data directory. Details: [Release 6.8](../archiv/Release-6.8.md).

## Document archive <!-- mailhelp-id:bedienung/dokumentenarchiv -->

Open **Search → Document archive** to find attachments by extracted text, filename,
sender, subject, type or arrival date. **Open document** shows the text, source email
and any available preview or original. Choose **Confirm category** to keep a correction.
All mailboxes share the terms in `document_categories` in `topics.yaml`.

**Additional source** opens another delivery of the same original. When references
match, compare the versions and confirm their relationship or separate them.
Choose **Mark as current** to select a version. Later deliveries do not change it.

On a task or event, choose **Choose document**, open the version and confirm **Link version**.
You can also choose a target in the archive. Check the content before accepting an
offer to switch versions. Links stay in Mailhelp. Removing one leaves other links intact.

Check the original before relying on any date. Mailhelp recognises German clauses,
one per line. For example, `Kündigung bis: 31.12.2027` gives a fixed date.
Combining `Vertragsende: 31.12.2027` with `Kündigungsfrist: 3 Monate vor Vertragsende`
gives 30 September 2027. Renewal terms are displayed as evidence. Mailhelp does not
assume a renewal, send notice or add anything to a calendar. Review the current version
again if the terms conflict or an amendment arrives.

## Privacy and export <!-- mailhelp-id:bedienung/datenschutz-und-export -->

The email view separates the display name from the address in the From header.
Add confirmed email addresses and authorised deputies as aliases for a person or
institution in personal context. Release the entry for the whole instance.
An unfamiliar name alone does not trigger a warning. A different address in the name,
a mismatch or a similar spelling may trigger one. Web and Telegram show the details
before a cancellation decision. Check unexpected changes through a known channel.
The header cannot prove identity.

Under **Settings → Privacy**, expand a row in **AI requests and data types** to
see the service, model, input categories and available source. Starting a request
does not establish receipt. A confirmed response does not imply a correct answer.
Receipt may remain unknown after an interruption. Records follow `metrics.enabled`
and `metrics.retention_days`. Reuse follows processing history retention.
Older records may lack information.

**Download export** creates an unencrypted ZIP for your session. Store it privately.
Your request is valid once for five minutes. Reopen Privacy after cancellation or
a change to the inventory. The archive includes an overview, structured data and
available originals under neutral names. Check `manifest.json` for missing parts,
empty categories and SHA-256 checksums. Find original names in `originals.json`.
There is no permanent download URL. Signing out cannot remove a copy you already saved.

## Usage, savings and slow steps <!-- mailhelp-id:bedienung/verbrauch-einsparungen-und-langsame-schritte -->

For each mailbox and step, the **Usage** page shows how many AI calls the prefilter and reused results
avoided in the chosen period. This count is recorded. The points and tokens next to it are an estimate:
Mailhelp multiplies the count by the median usage of real calls of the same mailbox and step. “n” gives the
number of these comparison values. Without one, a dash appears. Only the operator sees amounts of money.
The estimate starts no AI call.

**High daily usage** appears when today's usage is at least twice the median of the previous seven days.
If one of those days has no usage, there is no comparison. You can also set a fixed number of points under
**Settings → Costs and measurement**. The notice says when the point valuation changed. It does not stop
any processing.

Under **Problems**, **Three consecutive slow cases** names the affected step: AI processing, attachment
extraction, mail retrieval, queue or provider verification. The last three cases must have taken at least
one second and twice as long as usual, with at least eleven measurements. Large emails of 1 MB or more are
compared only with each other. Time spent waiting for your decision does not count. The notice disappears
once a case is back to normal speed.

The operator can set up two models per step, one for simple and one for demanding emails. Mailhelp chooses
exactly one of them before the call. **Privacy** shows the reason in the AI request under “Model selection”.
Without this setup, the fixed selection applies.
