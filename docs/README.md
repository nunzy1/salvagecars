# Project Documentation & Maintenance Guide

## 1. Purpose and use

This guide is the starting point for maintaining SalvageCars.com. It identifies the authoritative project documents, explains how to select and use maintenance tools, and establishes practical procedures for making, testing, integrating, and publishing changes.

Use this guide for operating procedures. Consult the individual standards for the detailed requirements that govern a particular change. The repository [README](../README.md) introduces the project; it does not repeat these procedures.

Maintain consistency without forcing every jurisdiction into identical content. Verify substantive requirements against official sources, and match regression testing to the scope and risk of the change.

## 2. Project file inventory and authoritative documents

### 2.1 Documentation

| Document | Purpose |
| --- | --- |
| [Repository README](../README.md) | Project introduction, high-level repository structure, and entry point to the documentation. |
| Project Documentation & Maintenance Guide (this file) | Living document index, routine maintenance, testing, change management, backup and release procedures. |
| [Design System](design-system.html) | Visual presentation, typography, colors, spacing, responsive behavior, accessibility, and interaction standards. |
| [Repository Architecture](repository-architecture.html) | Repository organization, file placement, deployment boundaries, and architectural decisions. |
| [Site Structure & User Navigation](site-structure-user-nav.html) | Homepage, seven question journeys, navigation, internal linking, URL conventions, and verification standards. |
| [Content Standards](content-standards.html) | Editorial voice, terminology, writing conventions, evidence, accuracy, and content requirements across the website. |
| [State Page Content Model](state-page-content-model.html) | Information to research for State Guidance, how to evaluate official sources, and how to reconcile state-specific requirements. |
| [State Page Template](state-page-template.html) | Required and conditional structure, presentation, section IDs, and contextual source links for individual State Guidance pages. |
| [Guide Page Template](page-templates.html) | Structure and presentation of educational guide pages. |
| [State Guidance Monitoring Checklist](State_Guidance_Monitoring_Checklist_v1.docx) | Authoritative monitoring cadence, source-review checklist, severity classifications, and review workflow. |
| [State Guidance Monitoring Tracker](State_Guidance_Monitoring_Tracker_v1.xlsx) | Records actual monitoring activity by jurisdiction and individual findings, actions, and changes. Includes Jurisdiction Tracker, Change Log, and Instructions sheets. |
| [Step 48 State Guidance Consistency Review](verification/step-48-state-guidance-consistency-review.md) | Accepted historical record of the Step 48 findings, decisions, implementation, testing, dispositions, and outstanding work at that time. |

The standards and operating documents are living references. Preserve accepted historical records rather than revising their descriptions of earlier events to match later implementation. Document subsequent decisions and completion of follow-up work in the appropriate living standards or separate verification records.

The December 20, 2026 Phase 1 technical acceptance closed the deferred production CSS and font work from Step 48, added the reviewed Hosting security policy and completed supplemental consent failure-handling verification. The current procedures reflect that accepted candidate. The historical Step 48 record remains unchanged; the separate Phase 1F acceptance record and detailed evidence are retained outside the deployable site. Candidate acceptance is not evidence of installation in a particular working copy or a live deployment.

### 2.2 Which document should I consult?

| Question | Authoritative document |
| --- | --- |
| What information should I research for a state page? | State Page Content Model |
| How should I organize that information? | State Page Template |
| How should I write it? | Content Standards |
| How should it look and behave? | Design System |
| How should visitors navigate to it? | Site Structure & User Navigation |
| Where should files and shared assets reside? | Repository Architecture |
| How should I structure an educational guide? | Guide Page Template |
| When should I monitor or review a jurisdiction? | State Guidance Monitoring Checklist |
| Where do I record a monitoring review or finding? | State Guidance Monitoring Tracker |
| Which test and release procedure should I follow? | Project Documentation & Maintenance Guide |
| What was accepted during Step 48? | Step 48 State Guidance Consistency Review |

When requirements overlap, use the document governing that requirement. Avoid maintaining independent copies of the same rules.

### 2.3 Website implementation

| File or directory | Purpose |
| --- | --- |
| `public/index.html` | Homepage, seven entry questions, and State Guidance directory. |
| `public/states/` | Individual State Guidance pages for all 51 jurisdictions. |
| `public/questions/` | Seven question-journey pages with state selection and relevant section destinations. |
| `public/guides/` | Educational guide directory and individual guides. |
| `public/vision/index.html` | Public-facing Vision. |
| `public/architecture/index.html` | Public-facing Architecture. Distinct from the repository architecture document. |
| `public/privacy/index.html` | Privacy Policy. |
| `public/terms/index.html` | Terms of Service. |
| `public/assets/js/privacy-consent.js` | Shared analytics preference and Privacy Choices behavior. |
| `public/assets/css/tailwind.min.css` | Generated, minified production stylesheet referenced by every public HTML page; rebuild from source rather than editing directly. |
| `public/assets/css/tailwind.LICENSE.txt` | Tailwind CSS license accompanying the generated CSS. |
| `public/assets/fonts/` | Seven local Inter WOFF2 font subsets and `Inter-OFL.txt`, the accompanying font license. |
| `public/assets/` | Directory for shared runtime assets used by the website. |
| `styles/tailwind.input.css` | Non-public CSS build input, including local font-face definitions. |

Update the inventory when shared assets are added, moved, or retired. Consult the Design System for typography and production styling requirements.

### 2.4 Configuration

| File | Purpose |
| --- | --- |
| `firebase.json` | Firebase Hosting configuration: public directory, Hosting exclusions and the reviewed five response headers; verify any subsequently configured redirects. |
| `tailwind.config.cjs` | Production CSS content scan for public HTML and JavaScript and the Inter/system-font stack. |
| `package.json` | Pinned Tailwind development dependency and the CSS build command. |
| `package-lock.json` | Locked dependency versions for reproducible installation; retain with the package manifest. |
| `.firebaserc` | Firebase project associations and aliases; verify the intended target before deploying. |
| `.firebaseignore` | Firebase-related exclusions where applicable. Verify the effective Hosting exclusions in the actual Hosting configuration separately. |
| `.gitignore` | Source-control exclusions for untracked files; does not remove already tracked files. |

### 2.5 Historical evidence and local working files

| Item | Treatment |
| --- | --- |
| `state-audit-reports/` | Generated state audit reports; retain meaningful comparison baselines and verification evidence. |
| `link-audit-reports/` | Generated external-link reports; retain comparison baselines and useful manual-review records. |
| `state-page-audit.md` | Generated earlier state structural audit report. |
| `site-link-audit.md` | Generated internal-link audit report. |
| Implementation checkpoints and ZIP archives | Retain selected known-good versions and rollback evidence in separate storage. |
| Local backup directories | Keep outside the working repository and hosting directory, with a separate secure backup. |
| `.firebase/`, `node_modules/`, debug logs, generated caches, and `.DS_Store` metadata | Local development artifacts; exclude from ordinary commits and deployed content. Retain the package manifest and lockfile, not the installed dependency tree. |
| Older draft Pages, RTF, and other working documents | Review for historical value, duplication, and sensitive information before archiving separately. |

An audit report describes the results of a specific run. It may no longer reflect the current website if files have changed since the audit. Run the appropriate audit again after relevant changes. When retaining a report for comparison, preserve the run date, audit script version, pages or jurisdictions checked, and findings.

### 2.6 Publication boundaries

| Material | Public Git repository | Hosted website |
| --- | --- | --- |
| Approved website runtime files | Yes | Yes |
| Approved project standards, maintenance guide, and repository README | Yes | No |
| Accepted historical records suitable for public disclosure | Yes | No |
| Maintenance scripts, build input, package manifest and lockfile | Yes | No |
| Generated runtime CSS, local fonts and their licenses | Yes | Yes |
| Monitoring checklist and tracker | Yes, after reviewing content for public disclosure | No |
| Raw reports, working notes, backups, caches, and local logs | Generally no; retain required evidence separately | No |
| Credentials, access tokens, private account information, and secrets | Never | Never |

The term “internal documentation” denotes the intended audience and purpose, not confidentiality. Files committed to a public repository may be publicly readable. Inspect candidate files and tracked-file status before publishing; do not rely on ignore rules alone. Protect confidential operational information in separately secured storage.

## 3. Routine maintenance and monitoring

### 3.1 Responsibilities

| Area | Maintenance activity |
| --- | --- |
| State Guidance | Verify official sources, current requirements, thresholds, procedures, and forms. |
| External links | Identify unavailable, moved, changed, or no longer relevant official resources. |
| Internal navigation | Maintain links, section anchors, and all question journeys. |
| Presentation | Preserve consistent formatting, responsive behavior, and accessibility. |
| Privacy | Maintain the approved analytics consent behavior and alignment with the Privacy Policy. |
| Documentation | Update the authoritative document when a requirement or procedure changes. |
| Security | Review relevant alerts, dependencies, account and hosting configuration, and publication boundaries. |

Use the [State Guidance Monitoring Checklist](State_Guidance_Monitoring_Checklist_v1.docx) as the authoritative operating schedule. Use the [Monitoring Tracker](State_Guidance_Monitoring_Tracker_v1.xlsx) to record progress and outcomes; do not keep an independent monitoring schedule in this guide.

### 3.2 State Guidance review workflow

1. Identify the jurisdiction and scope due for review in the checklist and tracker.
2. Open relevant official sources, compare the current guidance, and record verification details, including source URLs and effective dates where applicable.
3. Decide whether guidance needs updating, whether further investigation is necessary, or whether the review confirms no change is needed.
4. If a change is warranted, verify the evidence before editing. Use the State Page Content Model, State Page Template, and Content Standards; preserve the appropriate agency names, useful statutory thresholds, and state-specific distinctions.
5. Implement the affected change in the test project. Apply the testing matrix in Section 5 and follow the controlled release workflow in Section 6.
6. Record the actual monitoring date, outcome, and any changes in the tracker. Record publication and verification details when applicable.

A monitoring alert, an automated finding, or an agency announcement is a reason to investigate, not authorization to automatically change published guidance. Resolve conflicting or ambiguous evidence before publishing a substantive revision. Follow the monitoring checklist's response priorities for critical or significant findings.

### 3.3 Displayed review dates

The date displayed on a state page represents a substantive review of its guidance, not every edit or monitoring activity. Follow the [Content Standards](content-standards.html) and [State Page Template](state-page-template.html).

| Activity | Treatment of displayed review date |
| --- | --- |
| Verified change to an applicable threshold, inspection requirement, or other consequential guidance | Advance the date. |
| Substantive review confirming that the guidance remains accurate | May advance the date. |
| Typographical correction, removal of duplicate text, or formatting change | Do not advance the date for that reason alone. |
| Equivalent replacement of an obsolete resource link without a substantive guidance change | Do not advance the date for that reason alone. |

Record actual monitoring activity in the tracker independently of the page's displayed date. Do not mark a monitoring review complete before performing it.

### 3.4 Example: an official threshold changes

Verify the new requirement and effective date, identify any affected sections, update the test project and review date as appropriate, run the targeted State Guidance audit, check the relevant official sources and journey destinations, and inspect the changed page. Publish through the release workflow and verify the actual page afterward. Record the outcome in the tracker.

A change confined to one state does not, by itself, require repeating all 51 jurisdictions' manual checks. Expand the scope when the change affects shared functionality or other guidance.

## 4. Maintenance and verification tools

### 4.1 Inventory

The maintenance scripts reside at the project root, outside the website deployment.

| Script | Scope and requirements |
| --- | --- |
| [audit_state_guidance.py](../audit_state_guidance.py) | State page consistency, structural heuristics, question-journey mapping checks, and baseline comparison. Python 3.8+ standard library; offline. The accepted production-font-aware revision is version 1.0.2; the historical Step 48 baseline used 1.0.1. |
| [audit_external_links.py](../audit_external_links.py) | External reference inventory, live link checks, selective retries, comparison reports, and manual-review support. Python 3.8+ standard library; internet access for live checks. Inventory-only and comparison-only modes are offline. The archived version is 2.0.2. |
| [audit-site-links.py](../audit-site-links.py) | Internal links and fragment checks, including obsolete state-index references. Python 3 standard library; offline. |
| [check-question-navigation.py](../check-question-navigation.py) | Question-page dropdown destinations and HTML anchor checks. Python 3 and Node.js; offline. |
| [audit-state-pages.py](../audit-state-pages.py) | Earlier read-only structural audit. Python 3 and Beautiful Soup 4; offline. Retain pending assessment of its coverage relative to the newer audit. |
| [check_security_headers.py](../check_security_headers.py) | Checks the approved inline question scripts, single shared consent-script reference per page, script restrictions, and five configured global Hosting response headers. Python 3.8+ standard library; offline and read-only by default. |

Use the validated revision appropriate to the current working tree. Verify tool versions when supported and consult the script's help or documentation before running new options. Do not retire an earlier script solely because another tool overlaps with some of its checks.

### 4.2 Common commands

Run from the intended project root. These commands assume the validated script revisions and required local dependencies.

| Task | Command |
| --- | --- |
| Check state audit version | `python3 audit_state_guidance.py --version` |
| Audit one state (example) | `python3 audit_state_guidance.py --state montana` |
| Audit all jurisdictions | `python3 audit_state_guidance.py` |
| Check external-link audit version | `python3 audit_external_links.py --version` |
| Inventory external references, offline | `python3 audit_external_links.py --inventory-only` |
| Perform a comprehensive live external-link audit | `python3 audit_external_links.py` |
| Check internal links | `python3 audit-site-links.py` |
| Verify question journeys | `python3 check-question-navigation.py` |
| Verify security policy and approved script hashes | `python3 check_security_headers.py` |
| Check shared consent JavaScript syntax | `node --check public/assets/js/privacy-consent.js` |

To compare results, select an earlier `all-findings.csv` report covering the same jurisdiction or jurisdictions, produced by a compatible tool revision. Here is an example of a Montana comparison command used during Step 48:

`python3 audit_state_guidance.py --state montana --compare-with state-audit-reports/20261130-142632-760653/all-findings.csv`

For a new comparison, replace the report path after `--compare-with` with the path to the earlier Montana report you want to use. To compare all 51 jurisdictions, omit `--state montana` and select an earlier all-state report.

The external-link auditor supports selective retries using `--retry-from` and offline report comparisons using `--compare-only` with `--compare-with`; consult `--help` for the accepted inputs and options. A selective retry is not a fresh comprehensive audit. Use browser clicks for changed or uncertain links, including section destinations and access restrictions.

### 4.3 Interpreting results

| Result | Action |
| --- | --- |
| ERROR | Investigate and correct, or explicitly resolve the underlying issue. |
| REVIEW | Examine the finding and determine whether a change is warranted. Accepted, documented variations may remain. |
| INFO | Retain relevant context, such as the recorded review date. |
| Successful external HTTP response | Verify that the resource is relevant and still supports the accompanying guidance. |
| Redirect, uncertain fragment, or access restriction | Review the actual destination and browser behavior. |
| Temporary external-server failure | Investigate and retry before treating a source as permanently unavailable. |

An audit completing successfully does not establish that every finding is acceptable. Source heuristics do not prove browser behavior, visual rendering, accessibility, or legal accuracy. HTTP results do not establish the currency or relevance of a source. Use the appropriate manual checks with the automated tools.

Preserve dated output and useful comparisons in appropriate storage outside the deployed site. Keep the accepted baseline and enough evidence to distinguish a regression from an existing, accepted observation. The [Step 48 record](verification/step-48-state-guidance-consistency-review.md) describes the historical baseline; it is not a substitute for verifying the current working tree. The accepted Phase 1F version 1.0.2 all-jurisdiction run reported 0 ERROR, 36 previously accepted REVIEW and 51 INFO findings, with the ten previously deferred `font.inter` observations resolved. Compare against the appropriate dated report; do not edit a historical report or suppress a new finding simply to reproduce a count.

### 4.4 Production CSS build

The accepted build uses Tailwind CSS 3.4.17, pinned in `package.json` and `package-lock.json`. Public pages load `/assets/css/tailwind.min.css` instead of running the Tailwind Play CDN. Inter is served from local assets; no public page requires a remote font request. See the [Design System](design-system.html) for presentation and fallback requirements.

Run the build in the test working copy from its project root. Use a compatible Node.js and npm installation. Check the local versions before changing dependencies.

```bash
node --version
npm --version
npm ci
npm run build:css
```

Use `npm ci` when installing the locked development dependencies into the test copy; it replaces the installed dependency tree and may need network access. Ensure development dependencies are included. Reuse a matching verified installation for subsequent builds. The build writes `public/assets/css/tailwind.min.css` from `styles/tailwind.input.css` using `tailwind.config.cjs`. It scans public HTML and JavaScript, including classes used by the shared consent script. Keep the source, configuration, lockfile and generated stylesheet together in the reviewed change. Do not edit the minified file directly or commit `node_modules/`.

Rebuild when adding or removing public pages, changing utility classes or changing CSS inputs, font definitions, build configuration or dynamically applied classes. A wording-only change that cannot affect the generated styles does not require an unnecessary dependency installation. If a rebuild has no intended style changes, compare the output with the accepted stylesheet; investigate unexpected differences. Retain the Tailwind and Inter license files. Review dependencies and notices during maintenance; do not apply automatic dependency upgrades or fixes to an accepted release without reviewing and testing the result.

Verify that all affected pages still load the local stylesheet and that typography remains legible when Inter is unavailable. Include keyboard focus, responsive behavior and the consent interface when shared styling changes.

### 4.5 Security policy verification

Run `python3 check_security_headers.py` after changes affecting the public HTML, scripts, or Hosting headers and before a release. The checker compares the configured policy with the approved script locations and their content hashes; it does not make network requests or establish what a server actually sends.

The seven question pages have separately approved inline navigation scripts. A change to their script content, including whitespace, may change the Content Security Policy (CSP) hash. Review the navigation change and its consequences first. Only for an approved change to the existing navigation scripts, the explicit `python3 check_security_headers.py --update-script-hashes` option updates the hash list in `firebase.json`. This option writes the configuration; review its diff and run the read-only checker again. Unexpected scripts, new locations, new origins or other policy changes require separate review; do not weaken the policy simply to silence a finding. The shared external consent script is permitted as a same-origin asset, not by an inline hash.

Confirm the actual response headers and impacted behavior using the local Hosting emulator, then verify them independently on the deployed HTTPS site. Section 8 identifies the current security policy and release safeguards.

## 5. Proportionate regression testing

Test the affected functionality and its dependencies. Expand regression testing when a change affects shared functionality, introduces additional risk, or reveals unexpected findings.

### 5.1 Testing matrix

| Change | Minimum verification | Scope |
| --- | --- | --- |
| Typographical or minor wording correction | Review the source differences and inspect the affected page. | Targeted |
| Substantive State Guidance change | Verify official sources; run the individual-state audit; check affected content, links, and applicable journey destinations. | Targeted |
| External hyperlink replacement | Verify the actual browser click, relevance and destination or fragment; check hyperlink attributes and presentation. | Targeted |
| New or relocated state section | Verify stable section IDs, contextual links, and relevant question-journey destinations. Run the individual-state audit and internal-link checks where destinations change. | Expanded |
| State-specific formatting | Run the individual-state audit; inspect desktop and mobile presentation, and keyboard focus if link interaction is affected. | Expanded |
| Shared styling or typography | Rebuild production CSS when its inputs change; run sitewide source checks; inspect representative desktop and mobile pages, forced font fallback, keyboard and touch navigation, and affected consent controls. Include pages using state-specific or dynamically applied styles. | Broad |
| Homepage or shared navigation | Run internal-link and question-navigation checks, and manually exercise affected navigation paths, including representative state destinations. Verify the CSP script hashes when changing question-page navigation code. | Broad |
| Privacy/analytics policy or implementation | Ensure policy and actual behavior agree. Verify the consent cases in Section 5.3, including storage and cookie-access failures. Check analytics requests and reporting as appropriate. | Comprehensive |
| Hosting or security configuration | Verify impacted functionality, applicable response headers, HTTPS, redirects, domain behavior, and production availability. Include consent and external-resource behavior if restrictions change. | Comprehensive |
| Internal documentation only | Review content, document structure, relative references, and consistency with authoritative standards. Verify no website implementation change. | Targeted |

Choose representative pages with different content structures when shared changes affect all jurisdictions. Test an affected page directly rather than relying only on a representative sample. New or renamed routes and IDs require checks of incoming references. The matrix establishes a minimum starting scope, not a limit on investigation.

### 5.2 Acceptance criteria

- Preserve previously accepted functionality and meaningful state-specific variations.
- Investigate and resolve new errors or explicitly document why an observation is not a defect. Do not waive a known actionable error.
- Investigate new REVIEW findings; compare against the applicable accepted baseline.
- Perform manual browser checks when source inspection cannot establish actual behavior.
- Review file differences and confirm the intended files and outcomes.
- Record the scope, significant findings, dispositions, results, limitations, and acceptance.

For documentation-only changes, do not repeat unrelated site-wide browser tests unless the document change also affects the implementation or its governing requirements require an implementation change.

### 5.3 Shared analytics consent verification

The shared `public/assets/js/privacy-consent.js` implementation is used on all public pages. Validate it against the published Privacy Policy. The browser preference uses `salvagecars.analytics-consent.v1` in local storage. A valid record contains the analytics choice and timestamp; legacy accepted or declined values remain supported. Missing, unreadable or invalid choices do not enable analytics on a fresh page.

For a consent-related change, use a fresh browser context and an existing-preference context. Verify:

- Default choice: the banner is available and analytics is disabled; no analytics tag, collection request or analytics cookies should be introduced without acceptance.
- Decline and accept: the choice persists across navigation and reload when storage permits; the tag loads only following acceptance or a valid saved opt-in. Repeated acceptance does not add a second tag.
- Privacy Choices: visitors can reopen the control, cancel without changing the preference, and operate its controls with keyboard and mobile input.
- Withdrawal: the script disables analytics on the current page before attempting to persist the decline, attempts analytics-cookie removal, verifies the stored choice and normally reloads if the tag had been loaded or the previous preference was accepted. Check that subsequent pages remain declined when the preference is saved.
- Storage failure: an initial attempted opt-in is not enabled if the preference cannot be saved and read back. When withdrawal cannot be saved, the script attempts to remove the previous choice and verify removal; it retains the current-page disable state, explains the failure and avoids an automatic reload. If neither saving nor removing the stale record succeeds, persistence cannot be guaranteed across pages; the visitor is warned that analytics may resume and instructed to retry or clear site data. Test recovery and a deliberate later opt-in.
- Cookie access restrictions: removal is best effort; blocked cookie access must not prevent processing the decline. Cleanup is attempted again on a later disabled page. Verify unrelated cookies are not removed.

In automated failure tests, use synthetic analytics requests and cookies so the checks do not send visitor data to the live property. A local Hosting emulator isolates Firebase services for a demo project; it does not by itself prevent a live third-party analytics request after acceptance. When performing authorized manual live analytics checks, account for test traffic and verify requests and cookies in the browser, then verify reporting as appropriate. Actual production-domain consent behavior must be checked separately.

## 6. Controlled change and release workflow

Use a separate test working copy. Acceptance in the test project does not establish that GitHub or the hosted website has been updated, and does not authorize a production deployment.

Configure the local test copy to use a demo Firebase project rather than the production association. From the verified test root, explicitly select the demo project when starting the Hosting emulator, for example:

```bash
firebase emulators:start --only hosting --project demo-salvage-cars-consent-test
```

Check the reported local address and port before opening the site; shut down any unnecessary local server. Do not copy the test project's `.firebaserc` into the primary project. The primary project must retain its verified production association. Never run a production deployment command from the test copy.

1. Establish the current baseline. Identify the intended working copy, current accepted version, and recoverable backup or revision.
2. Define the change. Identify affected files, expected results, dependencies, and tests.
3. Implement the changes in the test project, consulting the relevant standards.
4. Verify and accept the changes. Run proportionate checks; review and resolve unexpected findings before proceeding.
5. Integrate the approved batch into the primary project using the explicit operations inventory described below. Preserve unaffected files.
6. Inspect and verify the resulting project and source-control changes. Commit only intended files and publish the accepted repository revision separately from hosting.
7. Confirm the intended Firebase project, Hosting site or target, deployment directory, effective ignore rules, and authorized release contents before deploying.
8. Verify the hosted website and domain behavior using the production checks appropriate to the release. Record the result, any limitations, and recovery information.

### 6.1 Integration inventory

Prepare an explicit change list against the actual working tree before modifying it. For each operation identify the source path, destination path if applicable, action, reason, and verification method.

| Operation | Verification |
| --- | --- |
| CREATE directory | Confirm the intended location and that it is required. |
| ADD file | Verify the new filename, contents, and references. |
| REPLACE file | Preserve the prior version and confirm the replacement matches the accepted revision. |
| MOVE file | Confirm the destination, references, dependencies, and absence of unintended duplicates. |
| REMOVE file or directory | Verify it is obsolete or unnecessary, not needed for rollback or references, and backed up where appropriate. |
| PRESERVE files | Confirm unaffected source files, configuration, and records remain intact. |

For example, to integrate an approved documentation update, start in the project root (the directory containing `public/`, `docs/`, and `firebase.json`). After confirming the change inventory and creating an appropriate backup:

1. Open the existing `docs/` directory. Create a subdirectory named `verification` inside it if one does not already exist. The resulting path from the project root is `docs/verification/`.
2. Place the accepted historical verification record in that subdirectory. For Step 48, the destination is `docs/verification/step-48-state-guidance-consistency-review.md`.
3. Place the approved Maintenance Guide at `docs/README.md`. Add or replace only the approved standards files in `docs/`.
4. Replace the repository introduction at `README.md` in the project root. Leave the monitoring checklist and tracker in `docs/` unchanged unless their revision was specifically approved.
5. Verify the resulting paths, file contents, document links, and preserved files against the change inventory before committing.

Use the confirmed, file-by-file inventory for each integration. Do not replace an entire directory or remove files without verifying the intended changes and preserving required contents.

### 6.2 Git inspection

Inspect both unstaged and staged changes from the intended primary working tree:

```bash
git status --short
git diff
git diff --cached
```

Review newly created or untracked files separately; ordinary diffs do not show their contents until staged. Verify paths and contents before staging, and review the staged changes again before committing. Check for already tracked artifacts that should be excluded. Verify the intended repository, branch, and accepted commit before pushing. Do not stage unrelated files or commit local backup directories, logs, private material, or generated report sets indiscriminately.

Git verification and Hosting verification are separate: a successful push does not establish which files have been deployed to the website.

## 7. Backup and recovery

| Recovery resource | Purpose |
| --- | --- |
| Full project backup | Recovery from significant integration, structural changes, or local loss. |
| Accepted implementation checkpoint | Restore a specifically verified working version. |
| Git commit history | Traceability and recovery of tracked source files. |
| Firebase release history | Recovery of an available prior hosted release, where applicable. |
| Separate secure backup | Protection against loss of the local machine or primary storage. |

Before significant changes, create and verify an appropriate known-good backup or checkpoint. Use meaningful, dated names and keep backups outside the project repository and Hosting content. Maintain an additional protected backup in separate storage. Git history does not replace a full project backup, and deployed releases do not necessarily contain the complete source or development records.

For example, store a dated backup in a dedicated sibling backup directory instead of beneath the active working copy. Retain the accepted comparison evidence and use SHA-256 checksums when verifying package integrity against a trusted record. A checksum is an integrity check, not a substitute for protecting the source and the trusted verification record.

If a production release introduces a significant problem, assess its impact, stabilize or restore the last known-good release as appropriate, verify the actual restored site, and investigate in the test project. Record the affected release, restoration, verification, and corrective action. Do not assume that a rollback of website content also restores separate DNS, account, analytics, or hosting settings.

## 8. Security maintenance and deployment safeguards

Maintain a dedicated security acceptance checkpoint before the initial production launch and revisit the relevant checks when configuration or functionality changes. Evaluate safeguards appropriate to the current static site; reassess security requirements as accounts, forms, external APIs, commercial listings, or other data-bearing features are introduced.

| Area | Required safeguard |
| --- | --- |
| Account security | Protect GitHub, Google/Firebase, and registrar accounts with strong authentication and secure recovery arrangements. Review account access and unnecessary privileges. |
| Credentials | Prevent exposure of tokens, passwords, private keys, service-account credentials, and secrets. Review available repository secret-scanning and push-protection settings. |
| Repository boundaries | Review tracked files, staged changes, and ignore rules; remove unnecessary publication of private material through a controlled cleanup. Exclude local environment secrets, credential files, dependencies, caches, generated audit reports and backup copies; inspect required source paths to confirm that exclusions do not hide them. |
| Hosting boundaries | Verify the actual deployment source, exclusions, approved files, and correct project and hosting target. |
| Dependencies and external resources | Review dependencies, third-party scripts, security alerts, and unnecessary remote resources. Use the Design System's production styling and font requirements. |
| Browser security | Maintain the reviewed five-header Hosting policy described below. Verify configuration and actual responses; review HTTPS enforcement separately after domain readiness. Test restrictions and affected functionality before approving policy changes. |
| Domain protection | Verify registrar account protection, renewal and locking settings where applicable, DNS records, domain ownership, HTTPS certificate behavior, and preferred-host redirects. |
| Privacy | Preserve the approved consent choices and analytics behavior. Verify privacy controls when scripts or security restrictions change. |
| Recovery | Maintain and verify recovery options and inspect relevant security or hosting alerts. |

The accepted Phase 1 Hosting configuration specifies these five global response headers:

| Header | Purpose in the reviewed configuration |
| --- | --- |
| `Content-Security-Policy` | Restricts loading and execution to the approved same-origin assets, hashed question scripts and required analytics origins; rejects unapproved scripts, inline event handlers, framing and other unneeded capabilities. Existing page and consent styles require inline-style permission; local fonts use the same origin. |
| `X-Content-Type-Options: nosniff` | Prevents MIME-type sniffing in applicable browsers; verify correct content types for served CSS, JavaScript and font files. |
| `X-Frame-Options: DENY` | Prevents framing, alongside the CSP framing restriction. |
| `Referrer-Policy: strict-origin-when-cross-origin` | Sets the general referrer behavior; retain the stricter `referrerpolicy="no-referrer"` on applicable official-resource hyperlinks. |
| `Permissions-Policy` | Disables camera, microphone, geolocation, payment and USB where supported. |

Use the actual `firebase.json` and the read-only checker (Section 4.5) as the policy source of truth rather than copying a second policy string into documentation. Verify the active policy in the emulator and on production. HSTS is not part of the accepted five-header configuration; consider it separately only after verifying HTTPS and domain redirects.

The broader account, repository and domain safeguards are requirements to establish and verify, not assertions that every setting has been enabled or integrated. Keep sensitive operational review records private. Use the current official provider documentation when configuring a particular service; do not add restrictive headers or change account or DNS settings without checking effects and recovery options.

## 9. Release verification checklist

Use this checklist for a release, scaling the individual tests to the change. Mark a nonapplicable item as such, with a brief reason rather than claiming it passed.

- [ ] Changes match the approved scope.
- [ ] An appropriate recoverable backup or restore point exists.
- [ ] Required automated and manual checks have passed.
- [ ] New findings have been resolved or explicitly dispositioned.
- [ ] No unrelated files, private material, or sensitive information are included.
- [ ] GitHub changes match the intended repository update (if applicable).
- [ ] The correct Firebase project, hosting target, and deployment contents have been confirmed (if applicable); check that the local test alias has not been carried into production.
- [ ] Production CSS has been rebuilt or confirmed current, and the applicable security-policy checks have passed.
- [ ] Production verification has passed (if deployed).
- [ ] Relevant monitoring, maintenance, and verification records have been updated.

For an initial launch or a domain/hosting change, verify that both `salvagecars.com` and `www.salvagecars.com` behave as intended; check the preferred canonical host, redirects, HTTPS, domain ownership, routing and error pages, affected links, privacy and analytics behavior, representative mobile/desktop and keyboard interactions, and applicable security and performance checks. Review search-related metadata and directives before release; actual indexing and search-result presentation require post-deployment observation and search-engine processing.

Production verification is evidence of the checks performed, not a guarantee that all possible defects or risks have been eliminated.

## 10. Keeping this guide current

Update the relevant authoritative standard when a requirement changes. Update this guide when procedures or the inventory change. Update the monitoring checklist when the operating cadence or review procedure governed by it changes, rather than duplicating those requirements here. Keep the tracker current with actual monitoring activities and verified outcomes.

Preserve accepted historical records. If subsequent work closes an outstanding item, record its completion separately rather than rewriting an earlier record as if the work were already complete.

Review links and relevant documents when relocating, retiring, or renaming a file. Revisit the testing and security procedures when the architecture, hosting, data processing, or project scope changes. Keep the root README concise and use it to direct readers here.
