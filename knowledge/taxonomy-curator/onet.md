# O*NET 31.0 Database

Sources: https://www.onetcenter.org/database.html ,
https://www.onetcenter.org/dictionary/31.0/excel/software_skills.html

- Current: **O\*NET 31.0**. Formats: Excel, CSV, JSON, MySQL/SQL Server/Oracle
  SQL, RDF (JSON-LD, N-Triples, RDF/XML, Turtle), Web Services APIs.
- **Software Skills** file (formerly "Technology Skills"): 31,821 rows of
  software/tool examples per O*NET-SOC occupation. Columns include
  **Hot Technology** (Y/N — "requirements frequently included across all
  employer job postings") and **In Demand** (Y/N — "frequently included in
  employer job postings for the particular occupation"; added in 27.1).
- Other files: Essential Skills, Transferable Skills, Occupation Data,
  **Job Titles** and **Sample of Reported Titles** (seed for JOB_TITLE patterns).
- **License: CC BY 4.0.** Required credit when we edit/add (we do):

> This page includes information from the O*NET 31.0 Database by the U.S.
> Department of Labor, Employment and Training Administration (USDOL/ETA).
> Used under the CC BY 4.0 license. O*NET® is a trademark of USDOL/ETA.
> [Our team] has modified all or some of this information. USDOL/ETA has not
> approved, endorsed, or tested these modifications.

## How we use it

1. Take Software Skills rows with Hot Technology = Y → software skill seeds
   (Python, SQL, Tableau, AWS, …). Dedupe across occupations.
2. Take Sample of Reported Titles for target occupations → JOB_TITLE seeds.
3. Put the credit text in `patterns/README.md` and the site footer.
