# Wittvolved native desktop acceptance

This record consolidates Ethan McLean's native M5 and M6 walkthroughs from December 4, 2026. Both records report macOS 26.6.2 and Python 3.12.2. The app was launched with `python -m src` using fictional demo data.

- [M5 source record](m5-desktop-acceptance.md) · Branch `feat/m5-student-discovery`. The review evidence is carried on rebuilt M5 commit `e480c56`.
- [M6 source record](m6-desktop-acceptance.md) · Branch `feat/m6-leader-editing`. The review evidence is carried on M6 commit `1318eca`.

The source records identify branches and review dates. They do not specify the exact checked-out commit for each native run. M7's fresh verification is recorded separately in the [evidence index](README.md).

| ID | Native procedure and expected outcome | Recorded outcome and screenshot |
| --- | --- | --- |
| AC-WV-01 | Launch as the student. The default catalog shows three clubs in name order. | **Pass.** [Catalog](screenshots/m5-catalog.png) |
| AC-WV-02 | Try a trimmed name, substring, tag, and an unmatched term. Clear the search. The matches, no-results message, and full list are shown at the appropriate steps. | **Pass.** [No matches](screenshots/m5-no-matches.png) |
| AC-WV-03 | Open Chess Club. The five profile fields are visible. | **Pass.** [Club profile](screenshots/m5-chess-profile.png) |
| AC-WV-04 | Check Chess Club's upcoming events in time order, then Photography Club's empty-event state. | **Pass.** The earlier meetup appeared first. [Events](screenshots/m5-chess-profile.png) |
| AC-WV-05 | Edit the Chess Club description, tags, activity status, and contact as the assigned leader. Reopen as the student. | **Pass.** [First profile capture](screenshots/m6-chess-edits.png). The [retest after restart](screenshots/m6-restart.png) shows the added tag after the layout fix. |
| AC-WV-06 | Create a future Chess Club event, edit its location, and reopen as the student. | **Pass.** One event with the corrected location was recorded. [Edited event](screenshots/m6-new-event.png) |
| AC-WV-06 / NFR-WV-03 | Leave a new event's title blank and attempt to save. The dialog identifies the field and keeps other input. | **Pass.** [Invalid title](screenshots/m6-invalid-event.png) |
| BR-03 / NFR-WV-01 | Open Hiking Club as Sample Leader and Chess Club as Sample Student. Neither view offers editing controls. | **Pass.** [Unassigned leader](screenshots/m6-edit-controls.png) · [Student](screenshots/m6-restart.png). Direct authorization denials are covered by integration tests. |
| NFR-WV-02 | Quit, relaunch, and open Chess Club as the student. The saved profile and updated event persist. | **Pass.** [Restart](screenshots/m6-restart.png) |

The M6 review identified clipping in long descriptions and wrapped tags. M6 fixed the layout, and the M7 offscreen regression suite passed both checks. The screenshots are the original native captures. The M7 branch adds verification artifacts with the same application behavior.
