# M4 diagrams

All 17 figures are also available as individually editable pages in the [combined Lucidchart document](https://lucid.app/lucidchart/9c8bb928-40ce-4dfa-b446-048fc2599a2c/edit?referringApp=chatgpt). Lucid may provide view-only access to older individual copies depending on account limits.

Each PNG is exported from its corresponding Lucidchart document and embedded in the Word and PDF reports.
Each .lucid archive contains the editable shapes, text, and connectors used to create the linked document.
To edit the source in Git, unzip the file and edit document.json. To recreate the document in Lucidchart, import the archive with the [Lucid Standard Import API](https://developer.lucid.co/docs/overview-si).

| Report caption | Purpose | Requirements and model references | Lucidchart | Editable source file | PNG export |
| --- | --- | --- | --- | --- | --- |
| Figure 1. Selected layered desktop design | Responsibilities, calls, and results within one process. | C-WV-01, NFR-WV-01–03, M3 Figures 05, 06, 10 | [Open in Lucidchart](https://lucid.app/lucidchart/d83e0a76-4c9f-486f-bf15-65c135c921ef/edit?referringApp=chatgpt) | [m4-fig-01-architecture.lucid](diagrams/sources/m4-fig-01-architecture.lucid) | [m4-fig-01-architecture.png](diagrams/m4-fig-01-architecture.png) |
| Figure 2. Alternative dependency structures | Widget-driven and ports-and-adapters dependencies. | M4 §2.1 and ADR-01, NFR-WV-01–03, C-WV-01 | [Open in Lucidchart](https://lucid.app/lucidchart/3149a8a8-7e30-42c1-bd27-c00be672044e/edit?referringApp=chatgpt) | [m4-fig-02-alternatives.lucid](diagrams/sources/m4-fig-02-alternatives.lucid) | [m4-fig-02-alternatives.png](diagrams/m4-fig-02-alternatives.png) |
| Figure 3. UML component diagram | Provided and required interfaces and external SQLite file access. | M3 Figures 05–06, 08–10, FR-WV-01–06, NFR-WV-01–03, M4 §8 | [Open in Lucidchart](https://lucid.app/lucidchart/49fc1bb9-6f02-4525-86eb-1c6e0de637ae/edit?referringApp=chatgpt) | [m4-fig-03-components.lucid](diagrams/sources/m4-fig-03-components.lucid) | [m4-fig-03-components.png](diagrams/m4-fig-03-components.png) |
| Figure 4. Local deployment | Desktop execution environment and per-user database file. | C-WV-01, NFR-WV-02, M4 ADR-02/03 | [Open in Lucidchart](https://lucid.app/lucidchart/da09c31b-ca02-4500-aa4d-407b8d794854/edit?referringApp=chatgpt) | [m4-fig-04-deployment.lucid](diagrams/sources/m4-fig-04-deployment.lucid) | [m4-fig-04-deployment.png](diagrams/m4-fig-04-deployment.png) |
| Figure 5. Conceptual ERD | Leader–club and club–event relationships, including multivalued tags. | M3 Figures 08–10, FR-WV-03–06, BR-03/06 | [Open in Lucidchart](https://lucid.app/lucidchart/a72f7595-4a57-40f7-a0b5-09b2809291d3/edit?referringApp=chatgpt) | [m4-fig-05-conceptual-erd.lucid](diagrams/sources/m4-fig-05-conceptual-erd.lucid) | [m4-fig-05-conceptual-erd.png](diagrams/m4-fig-05-conceptual-erd.png) |
| Figure 6. Logical relational ERD | Five SQLite tables, keys, and cardinalities. | BR-01/03/06, FR-WV-02/06, NFR-WV-02, src/schema.sql | [Open in Lucidchart](https://lucid.app/lucidchart/92358833-d025-4e7e-a93e-16528ce7a181/edit?referringApp=chatgpt) | [m4-fig-06-logical-erd.lucid](diagrams/sources/m4-fig-06-logical-erd.lucid) | [m4-fig-06-logical-erd.png](diagrams/m4-fig-06-logical-erd.png) |
| Figure 7. UML design class model | Service contracts, transaction boundary, and selected domain types. | M3 Figure 09, FR-WV-01–06, NFR-WV-01–03, M4 §§7–8.1 | [Open in Lucidchart](https://lucid.app/lucidchart/1702f48a-4f84-463a-b9de-785fd0b238dc/edit?referringApp=chatgpt) | [m4-fig-07-design-class.lucid](diagrams/sources/m4-fig-07-design-class.lucid) | [m4-fig-07-design-class.png](diagrams/m4-fig-07-design-class.png) |

## Review findings

- Matched all six original Word figures to recovered images. Retained PySide6, SQLite, the two alternatives, and the existing schema.
- Added Figure 7 for the manual’s class-model requirement. It uses the proposed §8 contracts and links to M3 Figure 09 for the analysis relationships. The TigerCare M4 example also refers to its M3 class model.
- Checked the logical ERD against src/schema.sql and compared the component interfaces with the proposed use cases and transaction behavior.

Teammate review is pending.
