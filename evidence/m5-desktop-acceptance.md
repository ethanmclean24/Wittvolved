# M5 native desktop acceptance

Work item [WV-W07, issue #15](https://github.com/ethanmclean24/Wittvolved/issues/15)

- Ethan McLean reported the review on December 4, 2026.
- macOS 26.6.2 and Python 3.12.2, as reported. The branch uses PySide6 Essentials as specified in `requirements.txt`.
- Branch `feat/m5-student-discovery`
- Demo database uses `sample_data.py` and `schema.sql`.
- Launch command `python -m src`

| Acceptance criterion | Desktop check | Expected result | Actual result and screenshot |
| --- | --- | --- | --- |
| AC-WV-01 | Launch the app with a blank search. | Chess Club, Hiking Club, and Photography Club appear in name order. | Pass. Full catalog displayed in [m5-catalog.png](screenshots/m5-catalog.png) |
| AC-WV-02 | Search for ` CHESS `, `hess`, `games`, and `zzzz`. Clear the query and search again. | The first three searches show Chess Club only. The fourth shows a no-match message. A blank search restores all three clubs. | [Pass](screenshots/m5-no-matches.png) |
| AC-WV-03 | Select Chess Club. | The profile shows the name, description, tags, activity status, and contact information. | [Pass](screenshots/m5-chess-profile.png) |
| AC-WV-04 | Read Chess Club’s upcoming events, then open Photography Club. | On a fresh database, Beginner Chess Meetup appears before Open Chess Night. Each row shows a title, date, time, and location. Past Chess Practice is hidden. Photography Club shows an empty-events message. | Pass, Meetup is before Open Chess Night. [Evidence](screenshots/m5-chess-profile.png) |

## Notes

Ethan accepted AC-WV-01–04. The native review found the interface functional and identified visual improvements for M6.
