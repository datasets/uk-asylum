On 30 September 2026, 41,000 people were waiting for a first decision on a UK asylum claim, down from a peak of 175,000 in June 2023. This dataset has quarterly Home Office figures on asylum claims, decisions and the backlog, by nationality.

## What stands out

- **The backlog fell by three quarters in just over three years.** The June 2023 peak is the highest since the quarterly series began in 2010. Counting main applicants alone, it fell from 134,000 to 33,000. In June 2023, half of the people waiting had waited a year or more; by September 2026 it was a quarter.
- **The backlog grew when decisions fell behind claims.** In 2022, 95,000 people claimed asylum and 23,000 got a first decision. In 2025, 102,000 claimed and 136,000 got a decision.
- **A smaller share now succeeds at the first decision.** The grant rate was 76% in 2022 and 38% in the year to September 2026. The lowest year since 2001 was 2004, at 12%. Among the 20 nationalities claiming most, it now runs from 91% for Yemenis and Sudanese to under 1% for Indians.
- **Claims have dropped by a third.** 74,000 people claimed asylum in the year to September 2026, down from 110,000 a year earlier. Of the 74,000, 26,000 had arrived by small boat.

## Data

- `quarterly.csv`: national claims, decisions, grant rate, withdrawals and people waiting.
- `claims-by-nationality.csv`, `decisions-by-nationality.csv`, `waiting-by-nationality.csv`: the same by nationality.
- `decisions-by-outcome.csv`: each type of grant, refusal, withdrawal and administrative outcome.
- `waiting-by-duration.csv`: people waiting by time waited.
- `claims-by-route.csv`: claims by small boat, visa and other routes, from 2018.

Claims and decisions start in 2001, people waiting in June 2010.

## Caveats

- **People or main applicants.** One main applicant is one case; "people" adds partners and children in the claim. The source has only main applicants for 2001, so people are blank that year. Grant rates use main applicants, as the Home Office does.
- **Decisions are first decisions**: grants plus refusals, without withdrawn claims or later appeals.
- **The waiting count changed in March 2023** with a new caseworking system. It counted open claims made since April 2006 before, and since March 2007 after. The Home Office also says some dependants waiting a year or more were left open by mistake, mainly before June 2026, so part of the fall in people may be corrected records. Main applicants are the safer comparison.
- **2026 claims and decisions are provisional.** Claims by route are official statistics in development, and rounded for 2018 and 2019.

## Source and licence

Home Office, [Immigration system statistics data tables](https://www.gov.uk/government/statistical-data-sets/immigration-system-statistics-data-tables), year ending September 2026, published 26 November 2026. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). DataHub added up the detailed tables and calculated the grant rates.

## Upkeep

Updated quarterly. The Home Office publishes in late February, May, August and November; a job checks every month and publishes if the data check passes. The figures quoted above are from the November 2026 release.
