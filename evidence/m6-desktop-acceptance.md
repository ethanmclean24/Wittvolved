# M6 native desktop acceptance

[WV-W08, issue #16](https://github.com/ethanmclean24/Wittvolved/issues/16)

- Ethan McLean reported the review on December 4, 2026.
- macOS 26.6.2 and Python 3.12.2, as reported.
- Branch `feat/m6-leader-editing`
- Demo database uses `sample_data.py` and `schema.sql`.
- Launch command `python -m src`

| Check | Action and expected result | Observed result |
| --- | --- | --- |
| AC-WV-05 · Profile updates | As Sample Leader, save a distinctive Chess Club description, tag, activity status, and contact. Switch to Sample Student and reopen Chess Club. All four edits appear and the club name is the same. | Pass. [Initial profile review](screenshots/m6-chess-edits.png). The [restart capture](screenshots/m6-restart.png) shows the added tag visible in the student profile after the layout fix. |
| AC-WV-06 · Event creation and editing | As Sample Leader, add a future Chess Club event with a unique name. Edit its location. As Sample Student, reopen Chess Club and verify exactly one row for that event with the corrected location. | [Pass](screenshots/m6-new-event.png) |
| AC-WV-06 / NFR-WV-03 · Invalid event | In the new-event form, enter a location and leave the title blank. Save. A title-specific error appears, the form retains the location, and the event list is unchanged. Cancel. | [Pass](screenshots/m6-invalid-event.png) |
| BR-03 · Editing controls | Open Hiking Club as Sample Leader and Chess Club as Sample Student. Editing controls are unavailable in both views. Direct write denial is covered in the automated tests. | Pass. [Unassigned leader view](screenshots/m6-edit-controls.png) and [student view](screenshots/m6-restart.png). |
| NFR-WV-02 · Restart | Quit and relaunch, then open Chess Club as Sample Student. Verify the profile changes and corrected event location persist. | [Pass](screenshots/m6-restart.png) |
