# Step 48 — State Guidance Consistency Review

**Project:** SalvageCars.com  
**Record status:** Accepted by the owner (Step 48H-2D)  
**Record date:** December 17, 2026  
**Implementation and test acceptance:** Step 48F and Step 48G closed  
**Intended repository location:** `docs/verification/step-48-state-guidance-consistency-review.md`

## 1. Purpose and scope

Step 48 established a consistent, accessible presentation for the State Salvage Vehicle Guidance while preserving jurisdiction-specific content, official references, and the navigation and privacy behavior already tested for SalvageCars.com.

This document is the historical record of that work: the initial findings, decisions, corrections, automated regression results, manual verification, accepted variations, and work carried forward. It is not a new set of design or editorial standards. The current standards belong in the respective project documents; ongoing operating instructions belong in the Project Documentation & Maintenance Guide and the state guidance monitoring documents.

The scope covered all 50 states and the District of Columbia, the seven homepage question journeys, and regression checks across the wider site. Step 48 did not constitute a new legal review of every jurisdiction, a comprehensive accessibility certification, a live external-link audit, or a production deployment.

The accepted implementation is installed in the local test project, `salvage-cars-consent-test`. As of this record, it has not been promoted to the primary development repository, GitHub, or the production Firebase Hosting site.

## 2. Review method and acceptance criteria

The review used a common presentation checklist, targeted source inspection, and a purpose-built Python audit, followed by controlled corrections and browser regression tests. The central editorial principle was to standardize presentation without forcing every state to have identical content or section structures. California and Alaska, for example, need not have the same amount of information or the same document lists.

Acceptance required:

- All 51 jurisdiction pages and all 357 journey mappings to remain available and resolvable.
- Correction of actionable source-level errors, with remaining review findings explicitly adjudicated or assigned to subsequent work.
- Preservation of state-specific agency names, official requirements, substantive statutory thresholds, and meaningful navigation destinations.
- Consistent reading, link, and recommendation-row presentation, including visible keyboard focus.
- Preservation of shared navigation and consent behavior.
- A reproducible test baseline, a rollback copy, and a record of any follow-up work.

The review proceeded through checklist definition, targeted inspection, audit development and calibration (Steps 48A–48C), pilot validation and requirements review, implementation and consolidated regression (48F), installation and owner-led browser testing (48G), and documentation reconciliation (48H).

## 3. Audit tool and baseline

### 3.1 State guidance audit

`audit_state_guidance.py` version **1.0.1** is a Python 3 source-level audit. It runs locally without network requests. It reads the jurisdiction pages, checks question-journey mappings, evaluates selected structural and presentation patterns, and produces severity-classified CSV and summary reports. It supports individual-state runs, all-state runs, and comparison against an earlier findings CSV.

| Classification | Meaning |
| --- | --- |
| ERROR | A source pattern that violates an expected requirement and merits correction or investigation. |
| REVIEW | A potentially inconsistent or ambiguous pattern requiring judgment; it is not necessarily a defect. |
| INFO | An informational observation, such as a recorded review date. |

The audit uses heuristics rather than a full browser CSS engine; it cannot independently establish legal accuracy, accessibility conformance, browser behavior, or the availability or content of external resources. Consolidated findings may represent multiple elements, so row counts are not counts of individual edits.

Version 1.0.1 was calibrated against eight previously examined jurisdictions: Montana, Delaware, Vermont, Alaska, Colorado, District of Columbia, Iowa, and New Hampshire. Across those pilots, version 1.0.0 produced 165 findings (27 ERROR, 131 REVIEW, 7 INFO); version 1.0.1 produced 80 (27 ERROR, 46 REVIEW, 7 INFO). All 27 error findings remained detectable. The reduction in review noise resulted from more precise source heuristics, rather than changes to the state pages. Controlled regression checks also exercised intentionally introduced defects.

Calibration addressed applicable CSS spacing and important modifiers, link presentation, consolidated locations and affected counts, section-specific typography, approved Vermont exceptions, disclaimer headings, and monetary thresholds. The review also retained the checks for a missing review date and font availability.

### 3.2 All-state baseline

The first comprehensive version 1.0.1 baseline accepted for this implementation was the owner's December 13, 2026 run:

`state-audit-reports/20261213-123830-343407/`

| Metric | Baseline |
| --- | ---: |
| Jurisdiction pages read | 51/51 |
| Journey mappings checked | 357/357 |
| Unresolved mapping patterns | 0 |
| ERROR | 159 |
| REVIEW | 259 |
| INFO | 50 |
| Total findings | 468 |
| Network requests | 0 |

A repeat baseline immediately before corrections reproduced these counts (`20261214-220820-447774`). The baseline deliberately included review observations that might be valid editorial or structural exceptions.

## 4. Implementation decisions and corrections

Changes were approved and implemented in defined groups, with a fresh audit and checkpoint after each group. Changes that were not required for this review were deliberately excluded.

### Group A — “About this guidance” disclaimer

- Standardized the disclaimer to two paragraphs across all 51 pages. Its first paragraph describes the educational purpose of SalvageCars.com and the role of government agencies and official resources. Its second paragraph preserves the jurisdiction's relevant agency references, explains the limits of the guidance, and directs visitors to verify current requirements before acting.
- Preserved the existing jurisdiction-specific agency names instead of replacing them with generic names. The consistent instruction to verify requirements with the appropriate government agency does not remove those specific references.
- Adopted a white presentation surface, subtle border, consistent rounding and padding, and consistent typography and paragraph spacing. Approved nested-container implementations were retained where the presentation met the intent.
- Resolved 230 disclaimer findings; 16 accepted nested-container observations remained.

### Group B — “What you should know” summary presentation

- Corrected heading, body typography, spacing and surface inconsistencies across 19 state files, without changing jurisdiction-specific explanatory material.
- Standardized the summary's white presentation surface, heading and prose styling.
- Retained variable subject matter and paragraph lengths where appropriate to the jurisdiction.
- Resolved all 53 summary-presentation findings.

### Group C — Editorial duplication and fee-related corrections

| Jurisdiction | Action |
| --- | --- |
| Alaska | Removed the sentence stating that inspections at a state DMV office are free; retained the information about who may conduct the inspection. |
| Delaware | Retained the principal inspection explanation. Streamlined the later instruction to obtain the Application for Title (Form MV214) from the Auto Theft Unit after a successful inspection. |
| Iowa | Retained the detailed parts-documentation explanation and replaced repeated material with an in-page link to the parts documentation section (`#parts-documentation`). |
| Colorado, Virginia, Washington | Removed one redundant link from each consecutive duplicate pair while preserving the meaningful official resource. |

Statutory and administrative monetary thresholds were intentionally retained where they explain vehicle classifications or disclosure requirements. They are not transaction fees. They remain subject to routine source review.

### Group D — Hyperlink styling and Montana contextual resources

**D1: Presentation.** Standardized the approved hyperlink presentation across 36 pages (492 individual links affected). The adopted link treatment uses blue text with an underline, a darker hover color, and visible keyboard focus. The normal and hover colors are `#1d4ed8` and `#1e40af`; the treatment includes semibold text and an underline offset. Keyboard focus is essential for visitors who navigate without a mouse; hover feedback alone is insufficient.

**D2: Montana.** Added six contextual hyperlink occurrences connecting readers to existing official statutory and forms resources, representing five unique destinations. Relevant statutes were linked in context, and the MV205 and MV207 form references used the existing Montana MVD forms directory rather than potentially fragile direct PDF URLs. The new links preserve Montana's established new-tab behavior. The no-referrer and appropriate relationship attributes were maintained.

The official-resource link protection `referrerpolicy="no-referrer"` was preserved throughout the corrections. Earlier checks had demonstrated that some official sites respond differently to a click originating from an external site than to a pasted URL; the protection reduces that avoidable failure mode without promising that every external server will remain available.

### Group E — Next-step recommendation navigation

- Updated Montana, Nebraska, Nevada, New Mexico and North Dakota: six existing recommendation rows per jurisdiction were made fully clickable.
- Corrected Michigan's six previously unlinked recommendations by connecting each to the relevant section of its state guidance.
- Used a full-row hyperlink containing the title and description, with consistent spacing, separators and keyboard focus.
- Preserved the existing destinations where they were already correct.

Michigan's destinations were:

| Destination fragment |
| --- |
| `#before-you-buy` |
| `#late-model-purchase-restrictions` |
| `#replacement-part-receipts` |
| `#tr-13a` |
| `#inspections-and-verification` |
| `#can-this-vehicle-return-to-the-road` |

The other 45 jurisdictions had no next-step navigation findings in the baseline under the checks implemented by version 1.0.1. That observation supports their consistency under the audit; it is not a claim that every possible interaction on every page was manually exercised.

### Group F — Body typography

Standardized 137 regular body paragraphs in Utah (29), Vermont (40), West Virginia (40), and Wyoming (28). Retained the intentionally smaller typography of official-document descriptions in Georgia, Illinois, North Carolina, and Ohio; those descriptions serve a distinct presentation role.

### Group G — Metadata, breadcrumbs, and review dates

- Reconciled the meta descriptions in Alabama, Colorado, and Delaware.
- Corrected the breadcrumb labels in Alabama, Arizona, and Delaware.
- Standardized the displayed date in Utah, Vermont, West Virginia, and Wyoming from October 13, 2026 to October 2026.
- Supplied the missing District of Columbia review date as October 2026, based on the owner's review of the page's history and recollection. This is an accepted month-level historical attribution, not an independently proven exact review day.

No jurisdiction's review date was advanced merely because of formatting, duplicate removal, or other presentation-only changes. A substantive change to guidance, such as a verified change to a statutory threshold, calls for a new review date when the substantive review is completed.

## 5. Progressive automated results

All rows below are the all-state version 1.0.1 audit reports preserved in the Group G checkpoint. Each run read 51 pages, checked 357 mappings, reported zero unresolved mapping patterns, and made no network requests.

| Stage | Report directory name | ERROR | REVIEW | INFO | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Baseline | `20261213-123830-343407` | 159 | 259 | 50 | 468 |
| Group A | `20261214-220842-663626` | 9 | 179 | 50 | 238 |
| Group B | `20261214-222345-748422` | 9 | 126 | 50 | 185 |
| Group C | `20261214-224648-111874` | 9 | 120 | 50 | 179 |
| Group D1 | `20261215-025506-487546` | 9 | 84 | 50 | 143 |
| Group D2 | `20261215-030505-244331` | 8 | 84 | 50 | 142 |
| Group E | `20261215-031032-524485` | 7 | 54 | 50 | 111 |
| Group F | `20261215-031615-359869` | 7 | 50 | 50 | 107 |
| Group G | `20261215-033313-432546` | 0 | 46 | 51 | 97 |
| Installed test project | `20261215-204238-139338` | 0 | 46 | 51 | 97 |

The final test-project audit eliminated all 159 ERROR findings, reduced REVIEW findings by 213 (82.2%), and reduced total findings by 371 (79.3%). The additional INFO finding records the restored District of Columbia review date; it is not a new error. The net reduction corresponds to 372 resolved original findings and one expected new informational observation, not 371 individual HTML changes.

## 6. Consolidated regression checks (Step 48F-3)

The implementation was compared against the protected original inventory before packaging.

| Area | Accepted regression result |
| --- | --- |
| Public-file inventory | 72 files; no file additions or deletions. All 51 state HTML files changed, with the other 21 files unchanged. |
| HTML page inventory | 67 HTML pages, including 51 state pages and 16 non-state pages. |
| Internal anchors | 895 existing IDs preserved, including 862 state-page IDs; no duplicate IDs identified. |
| Internal links | 954 before and 961 after; the increase reflects the approved new Iowa and Michigan destinations. No broken internal destinations or fragments identified by the consolidated source checks. |
| External links | 812 before and 815 after. Six new contextual occurrences in Montana, offset by three redundant links removed in Group C. |
| Government link protection | 803 to 806 .gov/.us link occurrences; no-referrer protection retained. Approved official-service exceptions were protected as well. |
| Header, footer and shared navigation | Existing HTML header elements, all 67 footers, and shared footer links preserved. The homepage retained the 51 jurisdictions and seven journeys. |
| Question journeys | All 357 state-to-journey mappings resolvable; the existing journey forms preserved. |
| Privacy controls | All 67 pages retained the shared privacy script reference and privacy choices control. The shared script remained byte-identical (7,061 bytes) and passed JavaScript syntax inspection. |
| Other material | Existing page titles, H1 headings, and unrelated scripts and styles preserved by the implementation. |

These are the accepted source-level regression results from Step 48F-3, not a substitute for browser interaction or live-network testing. The final package intentionally preserved nonfunctional filesystem artifacts and empty folders; their removal is separate repository-cleanup work.

## 7. Installation and reproducibility (Step 48G)

The owner created `salvage-cars-consent-test-backup-20261214`, stopped the local Firebase server, renamed the original public directory to `public-before-step48-20261215`, and installed the approved `public/` directory from the final package.

The owner confirmed 67 HTML files, 51 state HTML files, and the presence and expected size of the privacy-consent script. The local all-state audit reproduced the Group G counts exactly.

The relevant test commands from the test-project root were:

```sh
python3 audit_state_guidance.py --version
python3 audit_state_guidance.py
firebase serve --only hosting --port 5003
```

The test site was served locally at `http://localhost:5003`. The backup and renamed original directory were retained at acceptance; they allow recovery without modifying the original production project. These commands describe the historical environment, not production deployment instructions.

During preparation of this historical record, the uploaded baseline and final summary and all-findings files were checked directly against their archived Group G counterparts. All four comparisons were byte-for-byte matches. All 72 public files in the final installation ZIP also matched the Group G checkpoint byte for byte. The archive verification is distinct from the owner's confirmation of installation on the Mac.

## 8. Owner-led manual regression (Step 48G-4 through 48G-6)

The owner carried out the browser checks in the local test project and reported the results in the review conversation. The counts below are individual checklist confirmations, not unique pages, unique URLs, browser sessions, or automated test cases. Repeated checks of a function in different contexts are intentional.

| Category | Checks passed |
| --- | ---: |
| Desktop state presentation | 90 |
| Simulated mobile state presentation | 30 |
| Navigation, hyperlinks, keyboard and mobile interactions | 109 |
| Privacy and analytics consent | 64 |
| **Total** | **293** |

### 8.1 Presentation

Nine desktop state pages (New Hampshire, Montana, Michigan, Delaware, Vermont, Utah, District of Columbia, Colorado, California) passed ten checks each. New Hampshire, Montana and Michigan passed ten simulated mobile checks each. Mobile checks used responsive browser presentation; they do not replace later checks on physical devices.

The owner accepted the variations in where contextual links appear within Montana prose, and the variation in document-list/table presentation between New Hampshire and Vermont. Consistent presentation does not require uniform content structures.

### 8.2 Navigation and accessibility

| Manual coverage | Checks passed |
| --- | ---: |
| Michigan recommendation destinations | 6 |
| Michigan and Montana full-row click areas | 6 |
| Montana contextual hyperlinks | 6 |
| Iowa, Colorado, Virginia and Washington corrected hyperlinks | 16 |
| Seven question journeys (five checks per journey) | 35 |
| Homepage navigation and shared footer navigation | 13 |
| Keyboard contextual-link and full-row navigation | 13 |
| Simulated mobile full-row and contextual-link interactions | 14 |
| **Total** | **109** |

The journey acceptance covered one representative state for each journey:

| Journey | Homepage question | Test jurisdiction |
| --- | --- | --- |
| 1 | Can my salvage vehicle be rebuilt? | Michigan |
| 2 | What do the title brands in my state mean? | Montana |
| 3 | Does my vehicle need an inspection? | Delaware |
| 4 | How do I get my vehicle back on the road? | Colorado |
| 5 | What if I bought a vehicle from another state? | Alabama |
| 6 | How do I sell or transfer my vehicle? | California |
| 7 | What should I check before buying a salvage vehicle? | New Hampshire |

During testing, the owner corrected two test-instruction labels to the actual homepage wording. The sixth and seventh journeys above reflect those corrections; no page change was needed.

Keyboard testing confirmed that the browser's setting to allow Tab navigation to webpage links had to be enabled in Safari. With that configuration, the visible focus and keyboard navigation worked as intended. Montana's official-resource external links open a new tab, unlike the same-tab behavior of many other state-page external links. The owner explicitly accepted that existing variation.

### 8.3 Privacy and consent

| Manual coverage | Checks passed |
| --- | ---: |
| Initial/default consent | 6 |
| Declining analytics | 6 |
| Accepting analytics | 6 |
| Consent persistence | 6 |
| Analytics cookies, withdrawal, removal and withdrawal persistence | 14 |
| Simulated mobile privacy presentation and consent interaction | 16 |
| Supplemental regular-browser default and decline checks | 10 |
| **Total** | **64** |

The confirmed behavior included:

- No analytics consent was assumed before the visitor made a choice.
- Declining analytics left analytics disabled; the preference persisted on navigation and reload.
- Acceptance stored the affirmative preference. Regular Safari testing confirmed successful collection requests; private-browsing tracker protection prevented the expected requests in one of the test contexts. That was a browser restriction, not a website defect.
- Following affirmative consent, both analytics cookies were observed.
- Withdrawal through Privacy Choices removed those cookies and stopped subsequent collection in the tested environment; the withdrawn preference persisted.
- The desktop and simulated mobile interfaces, reopen and cancel behavior, and the supplemental default/decline tests passed.

The shared implementation uses the local-storage preference key `salvagecars.analytics-consent.v1`. The tests established observed behavior in the named test environment, not a universal guarantee across browsers, privacy settings, production domains, or future analytics changes.

No new website defect requiring correction was identified in the accepted owner-led manual regression sequence. The record does not claim exhaustive browser, assistive-technology, physical-device, or production-domain coverage.

## 9. Disposition of remaining audit observations

The final report contains 46 REVIEW and 51 INFO rows. Every remaining category was considered during Step 48G-7, and the owner accepted the dispositions. The 36 accepted review observations are not outstanding Step 48 correction defects; the ten font observations belong to the separate pre-launch implementation work.

| Audit rule | Rows | Jurisdictions or subject | Disposition |
| --- | ---: | --- | --- |
| `disclaimer.surface` | 16 | Rhode Island, South Carolina, South Dakota, Utah (4 each) | Accepted nested-container patterns. Source-level heuristic reports the outer container rather than the styled inner surface. |
| `fee.amount` | 11 | Minnesota, Mississippi, Nebraska, North Dakota, South Carolina, Virginia, Washington | Accepted substantive value and disclosure thresholds, not fees. Retain and monitor against official sources. |
| `body.type` | 4 | Georgia, Illinois, North Carolina, Ohio | Accepted specialized typography for 14 official-document descriptions. |
| `content.inspection` | 3 | Kansas, Missouri, New York | Accepted jurisdiction-appropriate terminology; a heading need not use the audit's anticipated wording when the required guidance is present. |
| `text.duplicate` | 2 | Nevada, Wisconsin | Accepted purposeful repetition that serves distinct reader needs in different sections. |
| `font.inter` | 10 | Alabama, Alaska, Arizona, Arkansas, Connecticut, Delaware, District of Columbia, Hawaii, Idaho, Mississippi | Deferred to the dedicated pre-launch font and production CSS work; not waived. |
| `date.age` | 51 | Every jurisdiction | Informational; review dates are present and use month/year presentation. |
| **Total** | **97** | | |

The font work must preserve readable text even when Inter is unavailable. The agreed direction is to favor reliable font loading and a system-font fallback rather than rely on a visitor having a particular font installed.

Review dates in the final report were distributed across September 2026 (37), October 2026 (13), and November 2026 (1). A date observation alone is not proof that legal requirements have changed. Monthly official-source monitoring remains the substantive review process.

## 10. Follow-up work carried forward

These items were not represented as completed by Step 48F or Step 48G.

| Work | Timing / purpose |
| --- | --- |
| Replace Tailwind Play CDN with production CSS; resolve Inter loading and fallback | Before launch. Include all 67 pages, state-specific styles and dynamically applied consent styles. Test rendering, link focus, responsive behavior and consent again after the change. |
| External-source accessibility | Recheck the previously unresponsive West Virginia legislative destinations for §§17A-1-1 and 17A-4-10, and the intermittent Alaska 2 AAC 92 destination, before deployment and during subsequent monitoring. Treat server availability separately from link correctness. |
| Repository cleanup | Review stray/empty folders and nonfunctional filesystem artifacts; preserve rollback copies and avoid publishing reports or backups inadvertently. |
| Search presentation | Review source-level metadata, sitemap, robots directives, canonical URLs and appropriate structured data before launch. Actual indexing and search-result presentation can be checked only after a public deployment and search-engine processing. |
| Documentation reconciliation | Update the design, architecture, navigation, content and template documents, and create the living documentation index and maintenance guide. |
| Final integration and verification | Promote approved changes from the test project to the primary project and GitHub in a controlled batch, with a final targeted regression and a verified backup. |
| Production hosting and domain | Configure Firebase Hosting and TierraNet DNS for `salvagecars.com` and `www.salvagecars.com`; confirm the preferred canonical host, redirects, domain ownership, HTTPS certificates, and production behavior. |
| Production smoke checks | Exercise actual-domain privacy behavior, analytics reporting, internal/external links, mobile devices, accessibility, error pages, redirects and performance. |
| Ongoing state monitoring | Continue monthly source monitoring using the designated checklist and tracker. Review statutory thresholds, source destinations, future effective dates, and substantive guidance as needed. |

Future audit-tool refinements may improve handling of nested surfaces, monetary thresholds, specialized description typography, purposeful repetition, jurisdiction-specific headings and externally defined font styles. Such refinements should be calibrated against the accepted version 1.0.1 baseline, not be used to conceal genuine defects.

The previously scheduled Colorado HB25-1189 follow-up remains on the monitoring agenda for June 1, 2027, ahead of the anticipated July 1, 2027 effective date. Confirm the current legislative and implementation information at that time; this historical record does not independently establish the law's future status.

## 11. Evidence and reproducibility index

Retain the original inputs and accepted checkpoints separately from public site contents. The following file and directory names identify the historical evidence; these are not links to files assumed to be tracked in the public repository.

| Evidence | Role |
| --- | --- |
| `salvage-cars-consent-test.zip` | Original supplied test-project snapshot, before the Step 48 corrections. |
| `step48F-1C-protected-inventory.json` | Protected inventory for regression comparison (the downloaded copy may have a numerical filename suffix). |
| `audit_state_guidance.py` v1.0.1 | Accepted local source-audit implementation. |
| `state-audit-reports/20261213-123830-343407/` | Comprehensive original baseline. |
| `step48-group-a-checkpoint.zip` through `step48-group-g-checkpoint.zip` | Individual implementation checkpoints; Group D also had a styling checkpoint. |
| `step48-group-g-checkpoint.zip` | Accepted implementation plus archived audit reports, including the original baseline and the progressive Group A–G runs. |
| `salvagecars-step48-final-public.zip` | Consolidated approved installation package containing the replacement public directory. |
| `state-audit-reports/20261215-204238-139338/` | Owner's post-installation audit report; the comparison against the Group G summary and all-findings CSV is exact. |
| `salvage-cars-consent-test-backup-20261214` | Owner's full pre-replacement backup. |
| `public-before-step48-20261215` | Owner's original public directory, renamed for local rollback. |
| Step 48F and Step 48G review conversation | Acceptance decisions, source-regression results, approved exceptions and owner's manual-browser checklist confirmations. |

The audit reports use `summary.txt`, `all-findings.csv`, `page-inventory.csv`, and `review-findings.csv`; certain comparison runs also include `comparison.csv`.

Archive identifiers confirmed during preparation of this record:

| Archive | SHA-256 |
| --- | --- |
| Final public installation ZIP | `8e817eb47c36479896c855cec0f1dfbc62513ea3963bd9409b0836ed7e88daf4` |
| Group G checkpoint ZIP | `5d8c8cf9c26e16b42f1c46dd3945198676a154de2bdb1a37a79e2f28c9bd6ec8` |

The report does not imply that all these artifacts must be committed to GitHub. The maintenance guide will identify which project documents, scripts, reports and archives belong in source control or separate retained storage.

## 12. Closure and future use

The owner accepted the consolidated source regression, installation verification, targeted desktop and simulated mobile testing, navigation and accessibility checks, privacy/analytics checks, and final dispositions. Step 48F and Step 48G are closed as of December 17, 2026. This establishes a tested local baseline for the remaining pre-launch work, not permission to bypass later release or deployment verification.

Step 48H is the documentation phase. Following approval, this record should remain a stable historical document. Future standards, maintenance procedures, source reviews and deployment decisions belong in the corresponding living project documentation, with new verification records created when needed.

**Owner acceptance:** December 17, 2026. The owner approved the record as written; Step 48H-2D is complete. No repository files, public site files, hosting configuration, or production deployment were changed in preparing this record.
