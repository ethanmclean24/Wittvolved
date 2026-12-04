# M3 diagrams

All 17 figures are also available as individually editable pages in the [combined Lucidchart document](https://lucid.app/lucidchart/9c8bb928-40ce-4dfa-b446-048fc2599a2c/edit?referringApp=chatgpt). Lucid may provide view-only access to older individual copies depending on account limits.

Each PNG is exported from its corresponding Lucidchart document and embedded in the Word and PDF reports. Figure 09 trims excess whitespace at the right edge.
Each .lucid archive contains the editable shapes, text, and connectors used to create the linked document.
To edit the source in Git, unzip the file and edit document.json. To recreate the document in Lucidchart, import the archive with the [Lucid Standard Import API](https://developer.lucid.co/docs/overview-si).

| Report caption | Purpose | Requirements and model references | Lucidchart | Editable source file | PNG export |
| --- | --- | --- | --- | --- | --- |
| 01 System context | System boundary and exchanges with both roles. | FR-WV-01–06, BR-07, C-WV-01 | [Open in Lucidchart](https://lucid.app/lucidchart/4762622b-e6ff-4793-b6c2-db1635b47474/edit?referringApp=chatgpt) | [m3-fig-01-context.lucid](diagrams/sources/m3-fig-01-context.lucid) | [m3-fig-01-context.png](diagrams/m3-fig-01-context.png) |
| 02 UML use-case model | Six goals and their assigned roles. | UC-01–06, FR-WV-01–06, BR-03 | [Open in Lucidchart](https://lucid.app/lucidchart/fc2254bb-d73a-4f00-bb58-87d30c5f2080/edit?referringApp=chatgpt) | [m3-fig-02-use-cases.lucid](diagrams/sources/m3-fig-02-use-cases.lucid) | [m3-fig-02-use-cases.png](diagrams/m3-fig-02-use-cases.png) |
| 03 Activity — discover a club | Browsing, search, retry, and opening a club. | FR/AC-WV-01–04, BR-01–02 | [Open in Lucidchart](https://lucid.app/lucidchart/055b2c45-a18c-45f2-9d3a-11a389be862b/edit?referringApp=chatgpt) | [m3-fig-03-activity-discovery.lucid](diagrams/sources/m3-fig-03-activity-discovery.lucid) | [m3-fig-03-activity-discovery.png](diagrams/m3-fig-03-activity-discovery.png) |
| 04 Activity — save a profile or event | Write access, validation, denial, and save paths. | FR/AC-WV-05–06, BR-03–05, NFR-WV-01/03 | [Open in Lucidchart](https://lucid.app/lucidchart/97f4ef52-0d92-429f-b2d2-76ffcea05797/edit?referringApp=chatgpt) | [m3-fig-04-activity-edit.lucid](diagrams/sources/m3-fig-04-activity-edit.lucid) | [m3-fig-04-activity-edit.png](diagrams/m3-fig-04-activity-edit.png) |
| 05 UML sequence — browse, search, and open a club | Query and record messages and optional club selection. | FR/AC-WV-01–04, BR-01–02, NFR-WV-03 | [Open in Lucidchart](https://lucid.app/lucidchart/f3e1d1ee-5e7f-4c2e-9607-a51c3029df19/edit?referringApp=chatgpt) | [m3-fig-05-sequence-discovery.lucid](diagrams/sources/m3-fig-05-sequence-discovery.lucid) | [m3-fig-05-sequence-discovery.png](diagrams/m3-fig-05-sequence-discovery.png) |
| 06 UML sequence — submit a club edit | Target resolution, scope checks, rejection, and persistence. | FR/AC-WV-05–06, BR-03–05, NFR-WV-01–03 | [Open in Lucidchart](https://lucid.app/lucidchart/e001ee58-a0ba-40ac-a717-23f89828ced6/edit?referringApp=chatgpt) | [m3-fig-06-sequence-edit.lucid](diagrams/sources/m3-fig-06-sequence-edit.lucid) | [m3-fig-06-sequence-edit.png](diagrams/m3-fig-06-sequence-edit.png) |
| 07 State model — event visibility | Local time and rescheduling determine upcoming visibility. | FR/AC-WV-04/06, BR-02/04 | [Open in Lucidchart](https://lucid.app/lucidchart/4efa48e7-0844-4bc4-816a-6b41ab55ff55/edit?referringApp=chatgpt) | [m3-fig-07-event-state.lucid](diagrams/sources/m3-fig-07-event-state.lucid) | [m3-fig-07-event-state.png](diagrams/m3-fig-07-event-state.png) |
| 08 Conceptual UML domain model | Identities, assignments, clubs, and events. | FR-WV-03–06, BR-03/06, NFR-WV-01 | [Open in Lucidchart](https://lucid.app/lucidchart/bb6d3eab-3ab5-468d-85a3-1fb934639f86/edit?referringApp=chatgpt) | [m3-fig-08-domain.lucid](diagrams/sources/m3-fig-08-domain.lucid) | [m3-fig-08-domain.png](diagrams/m3-fig-08-domain.png) |
| 09 UML analysis class view | Typed attributes, operations, and association multiplicities. | FR-WV-02–06, BR-01–06, NFR-WV-01 | [Open in Lucidchart](https://lucid.app/lucidchart/1d8cf26e-7f96-4df3-b0ac-e7e91e4a8712/edit?referringApp=chatgpt) | [m3-fig-09-analysis-class.lucid](diagrams/sources/m3-fig-09-analysis-class.lucid) | [m3-fig-09-analysis-class.png](diagrams/m3-fig-09-analysis-class.png) |
| 10 Level-1 logical data-flow diagram | Discovery and maintenance processes and their data stores. | FR-WV-01–06, BR-03/07, NFR-WV-01–02 | [Open in Lucidchart](https://lucid.app/lucidchart/f07ad652-a007-4f02-8e27-7b42d890a552/edit?referringApp=chatgpt) | [m3-fig-10-dfd.lucid](diagrams/sources/m3-fig-10-dfd.lucid) | [m3-fig-10-dfd.png](diagrams/m3-fig-10-dfd.png) |

## Review findings

- Matched all ten original Word figures to recovered images. Recreated the diagrams with editable shapes and checked them against M2 and the course manual’s §5 checklist.
- Matched the four external flow labels across the context diagram and Level-1 DFD.
- Retained the exact-now inclusion rule and the stored club association for event edits.

Teammate review is pending.
