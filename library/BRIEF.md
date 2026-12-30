# Writing brief: Govistudio library

Two collections, both published on www.govistudio.com.

- **Articles** (`/blog/<slug>/`): practical guides for an owner or manager. 550-800 words.
- **Feeds** (`/ai/<group>/<slug>/`): structured explainers of ONE AI system doing ONE job. 320-450 words.

## The bar
Each piece must be worth reading on its own. Before writing one, name (to yourself) the one thing a working manager in that trade would learn. If you cannot, pick another topic.
- Be concrete about the trade: the actual forms, roles, handoffs, timings, edge cases, vocabulary. A dental page must be impossible to turn into a physio page by swapping the noun.
- One search intent per piece. Never make variants of the same piece by changing city, industry or adjective.
- Vary structure between pieces: checklist, worked example, decision guide, step-by-step, teardown of a workflow, comparison, template (message scripts, forms, SOPs), common mistakes, questions to ask a vendor. Headings must be specific to the piece. Never reuse the same set of headings or a stock intro/closing.
- Open with the answer or the situation. No "In today's fast-paced world", no "In conclusion".
- Plain, short sentences. Sentence case headings. British/Indian English spelling for clinic pieces.
- Avoid: seamless, robust, leverage, unlock, revolutionise, game-changer, cutting-edge, delve, empower, elevate, landscape, "not just X, but Y", and em dashes. 

## Honesty rules (strict)
- NO invented statistics, percentages, survey results, client names, testimonials, case studies, prices or time savings. If arithmetic helps, use an explicitly labelled made-up example ("Say a clinic misses 4 calls a day...") and show the working.
- No claims about being certified or compliant. No legal, tax or medical advice: explain the operational side and say who to check with. Do not state specific tax rates, legal deadlines or penalties.
- No clinical guidance (doses, diagnosis, treatment choice). Clinic pieces are about running the clinic.
- Admit limits. Say what should stay with a person.
- Mention a Govistudio product only where it truly fits: at most one short passage per piece, and in at most about half of the pieces. Otherwise no product mention.

## Facts you may use
**Govistudio** builds AI agents that work inside tools a business already uses (booking systems, CRMs, email, spreadsheets), and custom software. Contact hello@govistudio.com.

**GoviHMS** (govihms.com, page `/products/govihms/`): clinic management for 25+ specialties, built for India. An alternative to Practo Ray and KiviHealth. Previously called GoviDental: never use the old name.
Specialties: Dental, General Practice, Paediatrics, Dermatology, Aesthetics & Med Spa, Hair Transplant, Eye Care, ENT, Orthopaedics, Gynaecology & Obstetrics, Fertility & IVF, Cardiology, Diabetes & Endocrinology, Urology, Psychiatry & Counselling, Physiotherapy, Chiropractic, Occupational Therapy, Speech Therapy, Dietitian & Nutrition, Diagnostic Lab, Imaging Centre, Ayurveda, Homeopathy, Veterinary.
What it does: one patient record with an AI summary of allergies, conditions and dues; specialty charts and starter procedures (tooth chart, skin body map, physio body-region chart, lab orders and results, etc.); a Today board (arriving, waiting, with the doctor, to bill, done); calendar, queue, waitlist; multi-sitting packages with dates worked out; GST invoices, instalments, payment plans, insurance claims; WhatsApp reminders, confirmations and one inbox for patient chats; AI assistant by typing or voice ("book Meera for Tuesday", "show today's overdue invoices"); inventory with low-stock flags, suppliers, purchase orders; roles, audit log, two-factor sign-in; DPDP tools (consent records, patient data requests, breach register); patient portal on the phone (online booking, bills, prescriptions, forms, payment link). Has an importer for Practo Ray export ZIP files (patients, procedures, appointments, treatments, invoices, payments, prescriptions, notes, expenses) that an administrator reviews file by file, plus CSV/Excel import. AI drafts and suggests; clinic staff review clinical, financial and patient-facing decisions.
Do not state GoviHMS prices, customer numbers, or uptime.

**Competitors.** Practo Ray: clinic management software by Practo, paid subscription; appointments, reminders, billing, e-prescriptions, records; connected with the Practo.com patient marketplace; Practo describes it as ABDM compliant. KiviHealth (spelled Kivi): Indian clinic management and EHR platform founded in 2015 and later acquired by Netmeds; appointments, records, prescriptions, billing, inventory, telemedicine, patient discovery. Published prices conflict between sources: never quote prices, tell readers to get a written quote. Be fair, never disparage, never claim a competitor LACKS a feature: say "ask them to show you...". For any other named third-party product, mention it only as an example of a category and claim nothing specific about it.

**ConcreteOS** (page `/products/concreteos/`): operations and money software for ready-mix concrete plants: contracts, dispatch checked against remaining contract quantity, delivery challans, invoices with Tally export, customer ledgers, collections, leakage alerts (over-delivery, fuel spikes), staff PINs and roles.

**India DPDP** (use lightly): the Digital Personal Data Protection Act 2023; Rules notified November 2025 with phased commencement. Tell readers to confirm current dates with an adviser.

## File format
Plain text, many pieces per file, about 10 pieces per file. File names: `<your-id>-01.md`, `<your-id>-02.md`, ... in your collection's folder. Each piece starts with a line `=== <slug>`; then `key: value` lines; then a blank line; then the body.

Article:

=== <slug>
title: 35-70 characters, specific, no brand name
desc: 110-155 characters, a plain summary
topic: <the topic given to you>

Opening paragraph.

## Specific heading
Text, - bullet lists, 1. numbered lists, | tables | with a header row, **bold**, [links](/blog/other-slug/).

## FAQ
### Question?
Answer.
(2-4 questions, only ones the body does not already answer)

Feed:

=== <group>/<slug>
title: 30-70 characters
desc: 110-155 characters
topic: <the topic given to you>
input: what comes in
processing: what the AI and the rules do with it
output: what comes out, and where it lands

One lead paragraph (2-3 sentences) defining the system precisely.

## <Specific heading>, e.g. a worked walk-through of one real case
...
## <Specific heading> about limits, what a person still decides, or how it fails
...
## FAQ
### Question?
Answer. (2-3 questions)

Slugs: lowercase, hyphenated, 3-9 words, unique across the site. Do not use em dashes or HTML. Only link to pages you have written yourself, `/products/govihms/`, `/products/concreteos/`, `/ai/` or `/blog/`.

## Process
1. Write your full topic list first, to `library/plans/<your-id>.txt` (one slug and title per line). Remove near-duplicates before writing.
2. Write files of about 10 pieces each with the Write tool. You write the prose yourself: NEVER generate pieces with a script, template or loop.
3. After every 2-3 files run `python3 scripts/check_library.py <your-id>` and fix what it reports.
4. Finish only when the checker prints PASS for your quota. Do not touch any other file in the repository, do not run git, do not spawn agents.
Your final message: the piece count and anything unresolved, in two lines.
