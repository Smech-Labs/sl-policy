# Smech Labs Hardware Risk Rating Framework (draft v0.1, 2026-10-29)

Status: draft for Smech to edit. Local file only; not published.
Levels 1, 5 and 6 are Smech's foundations; Levels 2 to 4 are now set as written below. The axes, scoring rule and example placements are proposals and are marked **[proposed]**. Example placements are provisional assessments, not verified findings; each one must cite its evidence (contract, datasheet, law) before it is relied on.

This framework is an internal risk tool, not legal advice. A rating says "this is how risky we judge it, and why", never "this provider broke the law".

## 1. What is rated

Anything Smech Labs would run its infrastructure or builds on. Two classes:

| Class | Examples |
|---|---|
| **Hosted** | Cloud, VPS, rented root/dedicated servers (Hetzner Cloud, Hetzner Robot dedicated, any hyperscaler) |
| **Physical** | Hardware that sits on Smech Labs premises or is bought or leased (own servers, lent racks such as Oracle Compute Cloud@Customer) |

## 2. The six levels

| Level | Name | Meaning |
|---|---|---|
| **1** | Open and compliant | **Physical hardware only.** Low risk. Fully open (open firmware, open interfaces, no vendor control plane), fully compliant with the law that applies to Smech Labs, no lock-in. Level 1 assumes Smech Labs controls the machine (owns it, holds the keys, can audit it), so hosted items can never be Level 1. |
| **2** | Low | *(Physical and Hosted)*  Compliant and open in practice. Small proprietary parts that cannot control us (closed CPU microcode, closed BMC), full root and export, EU provider, exit in days at no cost. |
| **3** | Moderate | *(Physical and Hosted)*  Compliant, but with real proprietary dependence or exit friction: a provider API we script against, closed management firmware we cannot replace, or a shared hypervisor we cannot audit. Data is always exportable and exit takes weeks, not months. |
| **4** | High | *(Physical and Hosted)*  Compliance rests on the provider's good behavior, or there is material lock-in: exit costs real money or time, or a non-EU authority could compel access and we can only reduce that by contract. Usable only with a written exit plan. |
| **5** | Severe, hosted | Fully non-compliant with the law that applies to Smech Labs, a severe breach of local law, and severe lock-in. **Applies to Cloud, VPS and Root Servers.** Assigned only from both sheets, verified (section 4a). |
| **6** | Severe, physical | The same severity as Level 5, **applying to physical hardware** (e.g. Oracle Compute Cloud@Customer, in Smech's assessment). Assigned only from both sheets, verified (section 4a). |

Which levels apply to which class:

| Level | Physical | Hosted |
|---|---|---|
| 1 | yes | no |
| 2 to 4 | yes | yes |
| 5 | no | yes |
| 6 | yes | no |

Levels 5 and 6 are one severity band split by what is being rated, so a rating of 5 or 6 always means "never relied on; experiments only". The best a hosted item can score is Level 2.

## 3. The axes **[proposed]**

Each item gets a score on every axis: 1 to 4 for any item, plus the severe band, which is **5 for a Hosted item and 6 for a Physical item** (a Physical sheet may not score 5, a Hosted sheet may not score 6, so a score never names a level the item cannot have). The level of the item is set by the **worst axis**, not the average, because one severe flaw is enough to make something unsafe.

| Axis | What it asks | 1 looks like | 6 looks like |
|---|---|---|---|
| **A. Legal compliance** | Does using it keep Smech Labs inside the law that applies (EU, GDPR, EU Data Act, Romanian law)? | Provider and data are under EU law, with contracts that meet it | Use or the provider's terms would breach applicable law |
| **B. Jurisdiction exposure** | Can a non-EU authority compel access (e.g. the US CLOUD Act for US-owned providers)? | Provider and parent are EU-owned and EU-based | Parent is subject to foreign compulsion and the data cannot be shielded |
| **C. Ownership and control** | Who owns the hardware, who holds the control plane, can it be disabled remotely? | We own it, we hold all keys | Provider owns it, can remotely disable or brick it, and forces decommission |
| **D. Lock-in and exit** | How hard, slow and costly is it to leave with our data? | Standard formats and hardware, exit in days at no cost | Proprietary format or hardware, exit is penalised, forced term |
| **E. Openness** | Are firmware, management stack and interfaces open and auditable? | Open firmware and open interfaces | Closed hardware and closed stack, no audit |
| **F. Availability and data access** | Do we keep root, console, and a full export at all times? | Full root, console, and export | No root or no export without provider consent |

Evidence for each score is written down: contract clause, datasheet, regulation article, or "unknown". An unknown scores one step worse than the best case until resolved, so unanswered questions cost points.

## 4. Rules

1. **Worst axis wins.** Level = highest axis score.
2. **Hosted versus physical.** An item whose worst axis is in the severe band (5 on a Hosted sheet, 6 on a Physical sheet) is rated 5 if Hosted and 6 if Physical; the parser rejects a 5 on a Physical sheet and a 6 on a Hosted sheet. Level 1 is reserved for Physical items; a Hosted item whose axes all score 1 is still rated Level 2.
3. **Unknown means not yet safe.** Missing evidence is recorded as "unknown" and scored one step worse than the best case until answered.
4. **Dated and re-rated.** Every rating records a date and a reviewer. Re-rate when the contract, ownership or law changes, and at least yearly.
5. **Level 4 needs an exit plan.** A Level 4 item needs a written exit plan before use.
6. **Levels 5 and 6 need both sheets, verified.** A Level 5 or 6 rating can only come from the standard sheet plus a completed, signed legal verification sheet (section 4a), run through `rate-from-sheet.py`. Nobody assigns it by opinion. Until both sheets exist, an item whose axes look like 5 or 6 is listed as **"suspected Level 5/6, unverified"**.
7. **Suspected and confirmed Level 5/6 items are for experiments only.** They may be used only with no personal data, no production dependency and a written end date. Smech Labs never relies on them.
8. **Nobody is accused.** Ratings describe our risk; evidence is quoted, and claims about a provider's legality are phrased as "assessed as", with the source.

## 4a. The sheets and the parser

One parser, `rate-from-sheet.py`, computes every rating from sheets. Nobody assigns a level by opinion.

| Level | You provide | Command |
|---|---|---|
| 1 to 4 | The **standard sheet** plus the contracts and other documents | `python3 rate-from-sheet.py standard.toml` |
| 5 and 6 | **Both sheets** (standard and legal verification) plus the contracts | `python3 rate-from-sheet.py standard.toml --legal legal.toml` |

**The standard sheet** (`standard-sheet-template.toml`) is needed for every item. It records the item, the assessor, the documents, and a score, a finding and a source (clause, article or page) for each axis A to F. A Level 4 result also needs an `exit_plan`.

**The legal verification sheet** (`legal-verification-sheet-template.toml`) is needed in addition when the standard sheet's worst axis is 5 or 6:
1. At least three signed reviewers: **contract**, **EU and Romanian law**, and **US law**. A data-protection reviewer is optional.
2. The documents they read, and their own score, finding and source for each axis.
3. Their legal determination on breach of EU/Romanian law and of US law, each with its legal basis.
4. Their axis scores replace the standard sheet's scores. They can confirm, raise or lower the level.

**Documents are checked.** Every document on a sheet needs a title, a file path (relative to the sheet) and a SHA-256 hash. The parser opens the file and compares the hash, so the contract on the sheet is provably the one that was read. If a hash is empty or wrong, the parser prints the file's real hash.

**What the parser refuses.** If the standard sheet's worst axis is 5 or 6 and there is no valid legal sheet, the result is "invalid sheet", never a Level 5 or 6. The same goes for an unsigned reviewer, a missing discipline, a sheet that doesn't match the standard sheet's item, a blank finding or source, a missing document, or a Level 4 without an exit plan.

File the sheets and the documents with the rating, so the evidence stays next to the number.

## 5. Provisional example placements **[all unverified, for Smech to confirm]**

| Item | Class | Proposed level | Why (axes) |
|---|---|---|---|
| Own open-firmware server on Smech premises | Physical | 1 to 2 | We own it and hold the keys (C, F); closed CPU parts keep it off 1 (E) |
| Hetzner dedicated (Robot) server | Hosted | 2 to 3 | EU provider (A, B); closed BMC and rented hardware (C, E); root and export (F); reasonable exit (D) |
| Hetzner Cloud VPS | Hosted | 3 | EU provider (A, B); shared hypervisor we cannot audit (E) |
| US hyperscaler region in the EU | Hosted | 4 | Parent subject to the CLOUD Act (B); proprietary APIs raise lock-in (D) |
| Oracle Compute Cloud@Customer | Physical | **suspected 6, unverified** | Smech's assessment: Oracle owns the rack, a roughly 4-year lend with forced decommission, remote disable (C); proprietary device (D, E); US parent under the CLOUD Act (B). No verified legal sheet exists yet, so under rule 6 this is a suspected rating. Smech Labs may experiment with it but does not rely on it. |

The Oracle row is Smech's own assessment. If the contract turns out to differ, the evidence column changes the score, not the framework.

## 6. How to use it

1. Copy `standard-sheet-template.toml` for the item and fill in every field. Attach the contracts and other documents, and add each file's path and SHA-256 (the parser prints the hash if you leave it empty or wrong).
2. Run `python3 rate-from-sheet.py standard.toml`.
3. If the worst axis is 5 or 6, the parser asks for the legal sheet. Have the reviewers fill in `legal-verification-sheet-template.toml`, sign it, and run the parser again with `--legal legal.toml`.
4. The parser's level is the rating. Level 1 to 3: usable (Level 1 only for Physical items). Level 4: usable only with the written exit plan. Level 5 or 6, or suspected 5 or 6: experiments only, never relied on.
5. Record the date and keep the sheets and documents together.

## 7. Open questions for Smech

1. Which law is the baseline: EU only (GDPR, Data Act), Romanian law, or both?
2. Should the framework be public (e.g. in the Smech Labs transparency collection) or stay internal?
3. Should the ratings of named providers be published, given a rating can be read as an accusation? Rule 8 mitigates this but does not remove it.
4. Who pays for the legal review behind a Level 5 or 6 sheet? A free option (digital-rights group or law clinic) may not cover US law.
