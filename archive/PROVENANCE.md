# Provenance

Raw files as downloaded from the Home Office on 22 December 2026 (release of 26 November 2026, year ending September 2026).

Found through https://www.gov.uk/api/content/government/statistical-data-sets/immigration-system-statistics-data-tables (page: https://www.gov.uk/government/statistical-data-sets/immigration-system-statistics-data-tables). The file addresses change every quarter; `scripts/build.py` looks them up by title.

| File | URL | SHA-256 | In git |
|---|---|---|---|
| asylum-claims-datasets-sep-2026.xlsx | https://assets.publishing.service.gov.uk/media/6afd7a71f24e0dfc46aa7f73/asylum-claims-datasets-sep-2026.xlsx | 0e691e88958be1b430a49e7db7fc5e054c5713619fef62be38f659d72e8c115e | no |
| asylum-claims-awaiting-decision-datasets-sep-2026.xlsx | https://assets.publishing.service.gov.uk/media/6afd7a512ee8ec8187b57007/asylum-claims-awaiting-decision-datasets-sep-2026.xlsx | 5d8913729f44da302d8fea0139f4e77172e61466132da2e95c2b1de795f53453 | no |
| asylum-summary-sep-2026-tables.ods | https://assets.publishing.service.gov.uk/media/6afd7ccf2ee8ec8187b5700c/asylum-summary-sep-2026-tables.ods | 7dc6655d5f546c221f4f7910a84ffecc3a3dc4f9e3447adfcbe48e24450172f6 | yes |

The two XLSX files feed the build and are too large to commit. The ODS summary tables are not used by the build: they were used to check it. Annual totals 2010 to 2025, the two latest 12-month periods, the top-20 nationality tables and the waiting times in our files all match them exactly.

## Terms

The GOV.UK page says: "All content is available under the Open Government Licence v3.0, except where otherwise stated". The files are marked "Crown copyright © 2026" and state no other terms. The licence (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) allows anyone to "copy, publish, distribute and transmit the Information", adapt it and use it commercially, if they acknowledge the source.
