# Source candidates

Checked 2026-12-03 with raw `curl` (UA `StudyCompassResearch/0.1`), not a rendered view. All 31 rows below are static HTML, robots.txt allows the path, and every excerpt was read in the fetched HTML. Amounts are as printed; years are the years the page states. "Level" is master or phd. A dash means the page does not state the field.

Caveats that apply across rows:
- UCC and UCD pages do not label the fee year. UCC's 2027/28 schedule lists the same business-analytics figure, so it is probably 2027/28.
- PoliMi non-EU tuition is the maximum band, charged automatically to non-EU students without a PoliMi scholarship.
- Non-EU tuition rows are not all comparable: per year, per programme, per semester.

| id | level | programme (proposed id) | fields visible in static HTML | static/JS | robots | excerpt |
|---|---|---|---|---|---|---|
| src-nz-canterbury-mai-programme | master | UC Master of AI (nz-canterbury-master-ai-2027) | duration 18 months FT; 180 points; intakes Feb/Jul; no tuition; no deadline | static | OK | "18 months full-time, up to 3 years part-time" |
| src-nz-canterbury-pg-intl-fee-estimates | master | UC Master of AI | tuition NZD 59,400 (2027), 67,950 (2026), 62,400 (2028), full programme, 180 pts | static | OK | "Master of Artificial Intelligence (MAI) 2026 Special Programme Fee: $67,950 (180 points) 2027 Special Programme Fee: $59,400" |
| src-nz-canterbury-phd-intl-fees | phd | UC PhD (nz-canterbury-phd-general-2027) | tuition NZD 9,084-10,940 per 120 pts (2027, subject-dependent); 360 pts | static | OK | "2027 annual fee estimate: $9,084 - $10,940 (subject-dependent) per 120 points" |
| src-nz-canterbury-doctoral-scholarships | phd | UC Doctoral Scholarship (nz-canterbury-doctoral-scholarship) | stipend NZD 32,650 per 120 pts + thesis tuition up to 360 pts; rounds close 15 Oct 2026 and 15 May | static | OK | "Financial assistance to a value of $32,650 per 120 points + tuition fees for thesis-only enrolment" |
| src-nz-auckland-mds-programme | master | Auckland MDataSc (nz-auckland-master-ds-2027) | tuition NZD 58,258 (2027, intl, annual); 180 or 240 pts; closes 8 Dec 2026 (S1), 4 Jul 2027 (S2) | static | OK | "International students NZ$58,258 ... Semester One 2027 8 December 2026" |
| src-nz-auckland-mbusan-programme | master | Auckland MBusAn (nz-auckland-master-ba-2027) | NZD 81,989.80 full 180-pt programme (2027); NZD 59,750 per year; 15 months; intl close 1 Feb / 1 Jul 2027 | static | OK | "International students: NZ$81,989.80 ... Quarter Two 2027 ... International 1 February 2027" |
| src-nz-auckland-doctoral-fees | phd | Auckland PhD (nz-auckland-phd-general-2027) | tuition NZD 9,378 per year (2027, same for domestic and intl); services fee NZD 9.65/pt | static | OK | "Doctor of Philosophy NZ$9,378.00" (2027 annual tuition, 120 points) |
| src-nz-auckland-doctoral-scholarship-intl | phd | Auckland Doctoral Scholarship (nz-auckland-doctoral-scholarship) | stipend up to NZD 35,468 pa, 42 months, plus tuition; no deadline on page | static | OK | "tax-free stipend of up to $35,468 pa ... for up to 42 months of full-time study" |
| src-au-unsw-mit-programme | master | UNSW MIT (au-unsw-master-it-2026) | AUD 63,000 first year and 130,500 to complete (labelled 2026, not 2027); CRICOS 061294J; terms 1-3 | static | OK | "2026 Indicative first year full fee $63,000* ... full fee to complete degree $130,500*" |
| src-au-anu-mmlcv-programme | master | ANU MMLCV (au-anu-master-mlcv-2027) | AUD 57,640 annual indicative; 2 years FT; 96 units; no deadline | static | OK | "Annual indicative fee for international students $57,640.00" |
| src-au-uq-mds-programme | master | UQ Master of Data Science (au-uq-master-ds-2027) | AUD 60,952 (2027, yearly, 16 units); 1.5 or 2 years FT; no deadline | static | OK | "AUD $60,952 2027" |
| src-au-adelaide-maiml-programme | master | Adelaide MAIML (au-adelaide-master-aiml-2027) | AUD 57,100 indicative annual; 2 years FT; Feb/Jul start; program code MAAIM; no deadline | static | OK | "Indicative annual fees ... $57,100" |
| src-au-sydney-rtp-international | phd | Sydney RTP (au-sydney-rtp-international) | stipend AUD 44,293 pa (2027); 100% tuition fee offset up to 14 research periods | static | OK | "RTP Stipend Scholarship ... $44,293 p.a. stipend (2027 rate)" |
| src-au-adelaide-research-scholarships | phd | Adelaide PhD (au-adelaide-phd-general-2027, au-adelaide-aurs-rtps) | stipend + 100% fee waiver, up to 4 yrs PhD; scholarship rounds (no dates in captured text) | static (HTML-escaped JSON blob) | OK | "a 100% tuition fee waiver for the duration of the award" |
| src-de-tum-informatics-programme | master | TUM MSc Informatics (de-tum-master-informatics-2027) | 4 semesters, 120 ECTS; periods WS 1 Feb-31 May, SS 1 Oct-30 Nov; no amount (links to tuition page) | static | OK | "Winter semester: 01 February - 31 May Summer semester: 01 October - 30 November" |
| src-de-tum-tuition-non-eu | master | TUM (same) | EUR 4,000 or 6,000 per semester now; 4,600 or 6,800 from WS 2027/28 | static | OK | "master's degree programs, they are usually 4,000 or 6,000 euros per semester" |
| src-de-mannheim-mmds-programme | master | Mannheim MMDS (de-mannheim-master-ds-2027) | 4 semesters (2 yrs), approx. 120 ECTS; spring window 15 Oct-15 Nov | static | OK | "Standard period of study : 4 semesters (2 years) ECTS credits : approx. 120" |
| src-de-mannheim-application-deadlines | master | Mannheim MMDS | fall 1 Apr-15 May; spring 15 Oct-15 Nov | static | OK | "Mannheim Master in Data Science (taught in English) 1 April - 15 May 15 October - 15 November" |
| src-de-mannheim-tuition-international | master | Mannheim MMDS | EUR 1,500 per semester, non-EU (Baden-Wuerttemberg rule) | static | OK | "tuition fees for international students in the amount of 1,500 euros per semester" |
| src-nl-rug-cs-programme | master | Groningen MSc Computing Science (nl-rug-master-cs-2027) | EUR 24,900 non-EU full-time (2026-27 and 2027-28); deadline 1 May 2027, start 1 Sep 2027; 120 ECTS (2 yrs) | static | OK | "non-EU/EEA 2027-2028 EUR 24900 full-time" |
| src-be-kuleuven-mai-application | master | KU Leuven Master of AI, advanced master (be-kuleuven-master-ai-2027) | deadline non-EEA 1 Mar 2027; EUR 9,493.92 standard / 5,613.12 reduced (2026-27) | static | OK | "for non-EEA-citizens: before March 1, 2027" |
| src-be-kuleuven-mai-fee-waiver | master | KU Leuven MAI fee waiver (be-kuleuven-mai-fee-waiver) | reduced fee EUR 5,613.12 (2026-27); 2027-28 amount to follow; all nationalities; one year | static | OK | "tuition fees will be reduced to EUR 5,613.12 per year" |
| src-it-polimi-lm-deadlines | master | PoliMi Laurea Magistrale, general (it-polimi-master-general-2027) | application 1 Oct 2026-28 Jan 2027; early bird 1 Dec 2026; results by end of May 2027 | static | OK | "Application period 1st October 2026 - 28th January 2027 (11.59pm CET)" |
| src-it-polimi-lm-fees | master | PoliMi (same) | max EUR 3,943.04 for ISEE-banded fee; non-EU reserved category pays maximum | static | OK | "gradually increases up to a maximum of EUR 3,943.04" |
| src-ie-ucc-business-analytics-programme | master | UCC MSc Business Analytics (ie-ucc-master-business-analytics-2027) | non-EU EUR 23,314; 12 months FT; non-EU close: until full or 15 June | static | OK | "Non-EU Fees EUR 23,314 ... no later than 15 June" |
| src-ie-ucc-computing-science-programme | master | UCC MSc Computing Science (ie-ucc-master-cs-2027) | non-EU EUR 29,614; 1 year FT; non-EU close: until full or 15 June | static | OK | "The Non-EU fee for this course is EUR 29,614" |
| src-ie-ucd-business-analytics-ai-programme | master | UCD MSc Business Analytics & AI (ie-ucd-master-ba-ai-2027) | non-EU EUR 26,710 Y1 FT; 1 year, 90 credits; no deadline (rolling) | static (host hub.ucd.ie) | OK | "MSc Business Analytics & AI (B857) Full Time ... nonEU Year 1 - EUR 26710" |
| src-ie-ul-pg-taught-fees-2026-27 | master | UL MSc Finance (ie-ul-master-finance-2026) | non-EU EUR 18,400 per year (2026/27) | static | OK | "Masters of Science in Finance EUR10200 EUR18400" |
| src-fi-aalto-doctoral-how-to-apply | phd | Aalto doctoral, Science programme (fi-aalto-phd-general-2027) | no tuition; SCI/ELEC continuous intake; ENG four rounds | static | OK | "Aalto University doctoral studies are free of tuition fees" |
| src-nl-tudelft-phd-fees-funding | phd | TU Delft PhD (nl-tudelft-phd-general-2027) | tuition EUR 11,000 per PhD programme (usually charged to the funding institute); 4-year contract | static | OK | "11,000 euros per PhD programme at TU Delft" |
| src-se-kth-phd-introduction | phd | KTH PhD (se-kth-phd-general-2027) | salary SEK 33,000-37,100 per month; no tuition mentioned | static | OK | "start at SEK 33,000 per month ... up to SEK 37,100" |

## Rejected / not crawlable

- Trinity College Dublin (tcd.ie): the AWS WAF returns a 202 challenge for robots.txt and pages. I did not bypass it.
- Monash, University of Melbourne (study/scholarships subdomains), Deakin, Griffith: HTTP 403 "Just a moment" bot challenge from raw requests, so not crawlable with httpx.
- Tilburg University and Bocconi: pages and robots.txt returned 403 to raw requests. UCD's main `www.ucd.ie` is also 403. Only `hub.ucd.ie` is reachable.
- University of Amsterdam: the fee amount is in a JS "check the tuition fee rates" tool, and the AI programme page has no deadline. The old `gss.uva.nl/deadlines` URL now redirects to the home page.
- University of Sydney Master of Commerce: the fee (A$64,800 in search snippet) is not in the static HTML. The RTP page is used instead.
- UNSW closing-dates page: only domestic dates; international dates are not on it.
- University of Limerick programme pages: HTTP 503 to raw fetch. Only the 2026/27 fee table is used. Search snippets showed other figures (EUR 18,900 and 21,500) that were not verified.
- RMIT Master of Finance listing: shows two plans (AU$38,400 and AU$50,880) with no clear per-programme mapping.
- Ghent University: fee pages state tariff formulas, but I did not verify a programme-specific amount. Not recorded.
- ANU `study.anu.edu.au` international application page: connection failed, so the deadline is unverified.
- DTU PhD salary page: dated April 2024 and a stale figure, so not recorded.
- Max Planck / ELLIS PhD programmes: only search snippets, no fetch. KTH `employment-1.527042` returned HTTP 500.
- Universitaly, Bologna: Italian public fees are ISEE-based per student, not a per-programme international amount. Bologna AI page fetched but had no extractable fee or deadline.

## Discovery sources (SPEC §8)

Not fetched except where noted; none are recorded as sources.

| source | fetchable? |
|---|---|
| DAAD | not tested in this pass |
| Study in NL | not tested in this pass |
| Study in Flanders | not tested in this pass |
| Universitaly | search returned no usable page; not fetched |
| Education in Ireland | not tested in this pass |
| Study with New Zealand (`studywithnewzealand.govt.nz`) | appears in search; scholarship list pages seen, not fetched or robots-checked |
| Erasmus Mundus catalogue | not tested in this pass |
| Mastersportal and similar | discovery only, never recorded |
