# Source candidates: AI/ML, Engineering (EU and NZ)

Checked 2026-12-03 with raw `curl` (UA `StudyCompassResearch/0.1`), not a rendered view. Every row below returned HTTP 200 and every excerpt was read in the fetched HTML (one is a PDF, read through a text extractor). Machine-readable entries are in `research/new-sources-ai-ml.json` (status `pending`, not yet in `data/sources.json`). Amounts are as printed; years are the years the page states. A dash means the page does not state the field.

Caveats that apply across rows:
- robots column: "OK" means robots.txt was fetched and allows the path; "no robots.txt (404)" means the host serves none.
- Fee pages shared by many programmes (TU Delft MSc, Auckland postgraduate, Galway postgraduate, Antwerp, Pisa, Bologna, VUB PDF) are listed once and cover every programme at that university.
- Non-EU rows are not all comparable: per year, per semester, per ECTS plus fixed amount, or ISEE-banded.
- Pisa and Bologna fees are income-banded for Italian students; the amount a Vietnamese student pays depends on a country table or the ISEE-parificato, which is not on these pages.
- The Radboud deadline row shows the date for the route the page displays; other routes (Dutch diploma, scholarship) differ.
- UCD does not label the fee year on the programme page.
- Already in `data/sources.json` and not repeated here: Canterbury MAI, KU Leuven MAI, TUM tuition (`src-de-tum-tuition-non-eu`), PoliMi general fees and deadlines.

| id | level | programme (proposed id) | fields visible in static HTML | static/JS | robots | excerpt |
|---|---|---|---|---|---|---|
| src-de-tuda-aiml-programme | master | TU Darmstadt MSc AI and ML (de-tuda-master-aiml-2027) | 4 semesters; English C1; no tuition; no deadline on page | static | OK | "Semesters 4 Language English C1" |
| src-de-tuda-master-deadlines | master | TU Darmstadt MSc AI and ML | online application 1 Dec 2026-15 Jan 2027 for the window the page announces (summer semester 2027 listing) | static | OK | "Artificial Intelligence and Machine Learning (in English) M.Sc. 01.12.26 – 15.01.27* WiSe / SoSe" |
| src-de-tuda-student-costs | master | TU Darmstadt (same) | no tuition for most programmes; semester fee only (amount not stated here) | static | OK | "most programmes are tuition-free, thanks to Germany’s state-funded higher education system" |
| src-de-tuda-deutschlandstipendium-faq | master | TU Darmstadt Deutschlandstipendium (de-tuda-deutschlandstipendium) | EUR 300 per month; international students eligible; merit-based; one call per year | static | OK | "The sum of the scholarship is 300 Euro per month" |
| src-de-tuebingen-ml-admission | master | Tuebingen International MSc Machine Learning (de-tuebingen-master-ml-2027) | deadline 30 Apr 2027 (WS 2027/28); non-EU EUR 1,500 per semester plus ~EUR 200 semester fee; no application fee | static | OK | "The deadline for applications for the Machine Learning Master program is April 30th, 2027." |
| src-de-tuebingen-ml-programme | master | Tuebingen MSc Machine Learning | 4 semesters; winter start only; course language English; deadline 30.4.2027; ECTS total not on page | static | OK | "Length of Course 4 semesters Start Winter semester (no intake in the summer semester)" |
| src-de-tum-rci-programme | master | TUM MSc Robotics, Cognition, Intelligence (de-tum-master-rci-2027) | 4 semesters; 120 ECTS; summer or winter start; German and English instruction; no amount (fee page in registry: src-de-tum-tuition-non-eu) | static (German text on EN URL) | OK | "Regelstudienzeit : 4 Semester Credits: 120 ECTS Hauptstandort : Garching" |
| src-de-kit-informatics-int-programme | master | KIT MSc Informatics (International) (de-kit-master-informatics-int-2027) | deadline 15 Jun (WS) / 15 Jan (SS); selection interview in English; GRE or GATE for international applicants | static | OK | "Application deadline : June 15 for winter term, January 15 for summer term" |
| src-de-kit-tuition-international | master | KIT (same) | non-EU tuition EUR 1,500 per semester; exemption list | static | OK | "tuition fees in the amount of EUR 1,500 per semester" |
| src-nl-uva-amsterdam-merit-scholarship | master | UvA Amsterdam Merit Scholarship, MSc AI | EUR 26,125; one award for Sep 2027; not a tuition waiver | static (HTML mostly script) | OK | "For the September 2027 start only one Amsterdam Merit Scholarship (AMS) of € 26,125 will be awarded." |
| src-nl-vu-incoming-master-scholarships | master | VU Fellowship Programme (VUFP) | merit tuition fee waiver for non-EU/EEA; deadline 1 Feb 2027; combinable with NL Scholarship | static | OK | "Our own VU Fellowship Programme (VUFP) is a merit-based tuition fee waiver." |
| src-nl-tudelft-msc-tuition-fees | master | TU Delft MSc, all programmes (nl-tudelft-master-cs-2027) | institutional rate MSc EUR 25,633 (2026/27) and 26,479 (2027/28); statutory 2,694 / 2,771 | static | OK | "Institutional rate BSc € 19.906 MSc € 25.633 BSc € 20.563 MSc € 26.479" |
| src-nl-tudelft-msc-dates-deadlines | master | TU Delft MSc Computer Science and Data Science and AI Technology | non-EU/EFTA deadline 15 Jan (23:59 CET) for the listed MSc programmes | static | OK | "15 January (23:59 CET) Application deadline for Non-EU/EFTA applicants for the MSc programmes" |
| src-nl-tudelft-cs-msc-programme | master | TU Delft MSc Computer Science | 120 EC, 24 months, English, September start | static | OK | "Credits 120 EC, 24 Months Type Regular study programme Mode Full-time" |
| src-nl-uu-ai-programme | master | Utrecht MSc Artificial Intelligence (nl-uu-master-ai-2027) | non-EU/EEA EUR 22,000 (2027-28); 2 years; Feb and Sep start | static | OK | "Non-EU/EEA students (institutional fee) 2027-2028: €22,000" |
| src-nl-uu-ai-admission-non-dutch | master | Utrecht MSc AI | Sep start: opens 1 Oct; 1 Feb scholarship deadline; 1 Apr non-EU | static | OK | "Application deadline for Non-EU passport holders 1 April" |
| src-nl-radboud-hcis-tuition | master | Radboud MSc AI, Human Centered Intelligent Systems (nl-radboud-master-ai-hcis-2027) | non-EEA EUR 19,555 (2027-28, may change); EEA 14,399; statutory 2,771 | static | no robots.txt (404) | "Institutional tuition fee non-EEA €19,555.00* * The institutional tuition fees are still subject to change." |
| src-nl-radboud-hcis-admission | master | Radboud MSc AI, HCIS | Sep intake: opens 1 Oct 2026; deadline 1 Jul 2027 as shown for the selected route | static | no robots.txt (404) | "Applications open from 01 October 2026 Application deadline 01 July 2027" |
| src-nl-radboud-scholarships | master | Radboud Scholarship Programme (overview) | partial scholarship for non-EU/EEA; amounts and 31 Jan deadline on the sub-page and deadlines page | static | OK | "The NL Scholarship is a partial scholarship for non-EU/EEA students who want to do their Master’s in the Netherlands." |
| src-nl-radboud-master-deadlines | master | Radboud Master's, shared deadlines | 1 Apr non-EU/EEA for Sep intake; 31 Jan with scholarship application | static | no robots.txt (404) | "1 April for non-EU/EEA students for Master’s programmes with September intake" |
| src-nl-rug-ai-programme | master | Groningen MSc Artificial Intelligence (nl-rug-master-ai-2027) | non-EU/EEA EUR 24,900 for 2026-27 and 2027-28; deadline 1 May 2027; start 1 Sep 2027; 2 years, 60 ECTS per year | static | OK | "non-EU/EEA 2027-2028 € 24900 full-time" |
| src-nl-rug-nl-scholarship | master | Groningen NL Scholarship | EUR 5,000 for first year; deadline 1 Feb 2027 (23:59 CET); requires offer | static | OK | "The deadline for the 2027–2028 academic year is 1 February 2027 (23:59 CET)." |
| src-nl-studyinnl-nl-scholarship | master | NL Scholarship (ex Holland Scholarship), national | EUR 5,000; participating universities for 2027-28 listed (UvA and TU Delft not listed) | static | OK | "The scholarship amounts to € 5,000. You will receive this in the first year of your studies." |
| src-be-vub-tuition-non-eer-2027-28 | master | VUB MSc Applied Sciences and Engineering: Computer Science (be-vub-master-cs-2027) | PDF: non-EEA EUR 1,500 + 80 per ECTS = 6,300 per 60 ECTS (2027-28); EEA rate for ICP (incl. Vietnam) and Master Mind awards | static PDF | OK | "Msc in Applied Sciences and Engineering: Computer Science EN € 1500 € 80 € 6300" |
| src-be-uantwerp-tuition-2027-28 | master | Antwerp MSc Computer Science: Data Science and AI (be-uantwerp-master-ds-ai-2027) | non-EEA EUR 1,500 + 105 per credit = 7,800 per 60 credits (2027-28) | static | OK | "increased rate for students with other nationalities: 1500 euro + 105 euro/credit (7800 euro for 60 credits)" |
| src-be-uantwerp-master-mind | master | Antwerp Master Mind scholarship | EUR 5,375 one-off plus EEA-rate tuition; 5 awards; deadline 1 Feb 2027; list includes Computer Science (Data Science and AI) | static | OK | "The application deadline for all Master Mind candidates is 1 February." |
| src-be-uantwerp-high-potential-incentives | master | Antwerp High Potential Incentive | reduced fee EUR 4,300 per 60 ECTS instead of 7,800 for selected non-EEA students | static | OK | "selected non-EEA students pay a reduced fee of 4300 euro for a full-time Master's programme of 60 ECTS credits" |
| src-be-uclouvain-tuition-fee-amount | master | UCLouvain Master Computer Science and Engineering, AI major (be-uclouvain-master-cs-ai-2027) | non-EU additional contribution EUR 4,175 on top of tuition unless exempt (Annexes 1-3 country list); transitional EUR 2,505 only to 2026-27 | static | OK | "required to pay an additional contribution (€4,175), which will be added to the full tuition fee" |
| src-be-uclouvain-epl-excellence-scholarships | master | UCLouvain EPL Excellence Scholarships | full UCLouvain tuition for two years if first-year results are satisfactory; call dates not stated | static | OK | "cover the full UCLouvain tuition fee for the duration of the Master’s programme (two years)" |
| src-be-kuleuven-inspiring-outstanding-2027-28 | master | KU Leuven Inspiring the Outstanding Scholarship | deadline 15 Jan 2027, 23:59 CET; one scholarship; eligible-country list not in static HTML | static | OK | "Application deadline 15 January 2027, 23.59 CET" |
| src-it-unibo-ai-how-to-enrol | master | Bologna LM Artificial Intelligence (it-unibo-master-ai-2027) | fee ISEE-based; page states non-EU admissions closed; dates are in the attached call | static | OK | "Tuition fees is calculated according to the 2026 ISEE certificate (Economic Situation Indicator)" |
| src-it-unibo-tuition-fees | master | Bologna (shared fee page) | fixed EUR 157.04 plus variable part; per-programme maximum is in an Italian PDF | static | OK | "ranges from a minimum of €157.04 to a maximum that varies depending on the programme" |
| src-it-pisa-aide-call-international | master | Pisa LM Artificial Intelligence and Data Engineering (it-pisa-master-aide-2027) | deadline 1 Feb 2027 23:59 GMT strict; results 12 Mar 2027 tentative; EUR 30 application fee | static | OK | "1 February 2027, 23:59 GMT (strict)" |
| src-it-pisa-tuition-fees | master | Pisa (shared fee page) | 2026/27: EUR 2,900 x country coefficient + EUR 140 tax for students with income abroad; country table is a separate file | static | OK | "students with income and/or assets abroad are automatically assigned a flat-rate tuition contribution" |
| src-it-pisa-aide-programme | master | Pisa LM AIDE | LM-32; 2 years; English; free admission | static | OK | "Degree Class: LM-32 - Computer systems engineering Department: INFORMATION ENGINEERING Admission: Free Duration: 2 years" |
| src-it-polimi-merit-scholarships | master | PoliMi merit-based international scholarships AY 2027/28 | English certificate due by 4 Mar 2027 for scholarship consideration; amounts and call are in a linked PDF | static | OK | "A valid certificate of English language proficiency must be submitted within March 4th, 2027 to be considered for a scholarship." |
| src-it-lazio-disco-borsa-fuori-sede | master | Lazio DiSCo regional scholarship (it-lazio-disco-borsa-di-studio), AY 2026/27 | fuori sede EUR 6,571.11; pendolare 3,590.71 (standard ISEE band); AY 2026/27 call | static | OK | "Lo studente fuori sede ha diritto a una borsa di € 6.571,11" |
| src-it-lazio-disco-international-faq | master | Lazio DiSCo international students | non-EU applicants use ISEEUP instead of ISEE | static | OK | "Sostituisce l’ISEE per il diritto allo studio se il tuo nucleo familiare risiede o ha redditi" |
| src-ie-ucd-advanced-ai-programme | master | UCD MSc Advanced AI, T413 (ie-ucd-master-adv-ai-2027) | non-EU EUR 33,055 per year (fee year not labelled); 1 year, 90 ECTS; Sept; no non-EU deadline; fee waivers EU only | static (host hub.ucd.ie) | OK | "Advanced Artificial Intelligence (T413) Full Time nonEU fee per year - € 33055" |
| src-ie-dcu-msc-computing-programme | master | DCU MSc Computing, DC836, AI major (ie-dcu-master-computing-ai-2027) | non-EU EUR 25,000; 1 year FT; non-EU closes 1 Jul 2027; Faculty scholarship EUR 4,400 off 2027-28 fee | static | OK | "Full time EU Status Fee €8,100 Non EU Fee. €25,000" |
| src-ie-ucc-ds-ai-programme | master | UCC MSc Data Science and AI, CKR49 (ie-ucc-master-ds-ai-2027) | non-EU EUR 29,614; 1 year FT; non-EU closes 8 Feb 2027; start 6 Sep 2027 | static | OK | "Non-EU Fees €29,614 Closing Date February 8, 2027" |
| src-ie-galway-pg-fees-2027-28 | master | Galway MSc Computer Science-AI, 1MAI1 (ie-galway-master-cs-ai-2027) | non-EU EUR 29,450 p.a. incl. levies (2027/28); EU 9,300; multi-programme table | static | no robots.txt (404) | "1MAI1 Computer Science-Artificial Intelligence (MSc) €9,300 p.a. 2027/28 €29,450 p.a. 2027/28" |
| src-ie-galway-cs-ai-programme | master | Galway MSc CS-AI | 1 year FT; 90 ECTS; Sept 2027 intake | static | no robots.txt (404) | "Next Intake September 2027 Duration 1 year, full-time ECTS Weighting 90" |
| src-ie-hea-goi-ies | master | Government of Ireland International Education Scholarship (ie-goi-ies) | 2027 call not yet published on page; eligibility and amount not stated here | static | OK | "Information on the 2027 call will be published on this webpage in due course." |
| src-nz-auckland-mai-programme | master | Auckland MAI (nz-auckland-master-ai-2027) | NZD 57,292-57,293 per year (2027, intl); 120 or 180 points; closes 8 Dec 2026 (S1 2027) | static | OK | "International students NZ$57,292 – $57,293" |
| src-nz-auckland-pg-international-fees | master | Auckland (shared PG international fee page) | 2027 fee per point by subject, annual fee based on 120 points | static | OK | "2027 fees Postgraduate course subject Tuition fee per point Annual tuition fee based on 120 points" |
| src-nz-massey-minfsc-programme | master | Massey MInfSc (nz-massey-master-infsc-2027) | 1 year 6 months FT, 180 credits; research or professional pathway; fee not in static HTML of this page | static | OK | "Time to complete 1 year 6 months full-time (180 credits)" |
| src-nz-canterbury-intl-equity-scholarships | master | UC Southeast Asia High Achievers Scholarship | postgraduate NZD 20,000 first-year contribution; rounds close 24 Oct (S1) and 30 Apr (S2) for 2027 | static | OK | "Postgraduate: A contribution to tuition fees of $20,000 paid in the first year of study." |

## Rejected / not crawlable

- Saarland University (MSc Data Science and AI): robots.txt returned HTTP 403 to raw requests, so the robots rules could not be read. Not recorded.
- Trinity College Dublin (tcd.ie): the AWS WAF returns a 202 challenge for robots.txt and pages. Not bypassed.
- Victoria University of Wellington (wgtn.ac.nz), University of Otago (otago.ac.nz), AUT (aut.ac.nz): HTTP 403 to raw requests, including robots.txt. Programme, fee and scholarship pages for these three are not recorded.
- UCD main site (`www.ucd.ie`, including the global scholarships section): HTTP 403. Only `hub.ucd.ie` is reachable.
- DSU Toscana (`dsu.toscana.it`): robots.txt fetch failed and the scholarship page redirected, so not recorded.
- University of Amsterdam MSc AI: the fee calculator is script-driven and the programme page has no deadline in static HTML. Only the Amsterdam Merit Scholarship page is recorded.
- Vrije Universiteit Amsterdam MSc AI: the Master's fee-rates page has no per-programme amount in static HTML (the amounts sit in separate documents). Only the scholarship page is recorded.
- Utrecht Excellence Scholarship: the official page says it is no longer offered from 2026-2027 ("will no longer be offered for programmes starting in the 2026–2027 academic year").
- Orange Tulip Scholarship: no current Vietnam-specific page found. The Utrecht page lists other countries and I found no 2027 Vietnam programme.
- Radboud Scholarship Programme detail page (`ru.nl/en/education/scholarships/radboud-scholarship-programme`): returned 404 on raw fetch; only the overview page is recorded.
- Sapienza AIRO: the English course page gives language only, and the fee band table was not reachable from the static pages I could fetch. Not recorded.
- Bologna AI: the programme page says non-EU admissions have closed and points to an attached call; the per-programme maximum fee is in an Italian PDF I did not read. Only the two pages above are recorded.
- ER.GO (Emilia-Romagna) scholarship pages: eligibility described but amounts are not in the static HTML. Not recorded.
- Massey MInfSc: the programme page shows duration and credits but no fee; the fee figure found on Massey pages belongs to a postgraduate diploma page.
- KU Leuven Faculty of Engineering Science fee waiver 2027-28: page states automatic consideration but gives no amount or deadline in static HTML. Not recorded.
- Science@Leuven Scholarship: the 2027-28 page lists a 15 February 2027 deadline, but no Computer Science or AI master's programme was confirmed eligible. Not recorded.
- VUB Master Mind page: the deadline shown is for 2026; no 2027 date. Not recorded.
- Manaaki New Zealand Scholarships: the MFAT and nzscholarships pages fetched contain no Vietnam or AI-specific information. Not recorded.
- Auckland International Student Excellence Scholarship: the page URL I tried returned 404. Not recorded.
- DAAD, Thomas Weiland Foundation, SECAI, Invest Your Talent in Italy, VLIR-UOS, Justus and Louise van Effen: not researched in this pass.

## Discovery sources (SPEC §8)

| source | fetchable? |
|---|---|
| Study in NL (`studyinnl.org`) | yes, robots OK; NL Scholarship page recorded above |
| HEA Government of Ireland scholarship page (`hea.ie`) | yes, robots OK; recorded above |
| DAAD, Study in Flanders, Universitaly, Education in Ireland, Study with New Zealand, Erasmus Mundus catalogue | not tested in this pass |
