# SalvageCars.com

SalvageCars.com provides educational information about salvage vehicles, including state-specific title and registration guidance, question-based navigation, and guides to help visitors make informed decisions. The site covers all 50 states and the District of Columbia. Guidance directs visitors to the appropriate government agencies and official resources for current requirements.

The website consists of static HTML pages and shared assets, with Firebase Hosting as the hosting platform. Its production styles are generated with Tailwind CSS, and Inter is served locally with a system-font fallback. Optional analytics are controlled by a shared consent script.

## Repository structure

```text
public/
  index.html                 Homepage
  states/                    State Guidance pages (50 states and DC)
  questions/                 Seven question journeys
  guides/                    Educational guides
  vision/                    Public Vision
  architecture/              Public Architecture
  privacy/                   Privacy Policy
  terms/                     Terms of Service
  assets/                    Shared website assets
docs/                        Project documentation and maintenance guide
styles/                      Production stylesheet source
tailwind.config.cjs          Tailwind content and theme configuration
package.json                 CSS build command and development dependency
package-lock.json            Locked build dependencies
firebase.json                Firebase Hosting configuration
.firebaserc                  Firebase project associations and aliases
.firebaseignore              Firebase-related exclusions, where applicable
.gitignore                   Source-control exclusions
```

Audit and verification scripts and CSS build tooling are maintained outside the deployed website content. Deploy only the approved runtime files under `public/`. The build dependencies are not required by visitors.

## Project documentation

See the [Project Documentation & Maintenance Guide](docs/README.md) for the document inventory, authoritative standards, monitoring procedures, audit tools, regression testing, backup and recovery, and release safeguards.

## Development and publication

Make and verify changes in a separate test working copy before integrating them into the primary project. Use the local Firebase Hosting emulator with an explicitly selected demo project; confirm its local address and port before testing. Refer to the maintenance guide for the CSS build and security verification procedures.

Review the intended changes, verify the selected Firebase project and hosting target, and follow the release checklist in the [maintenance guide](docs/README.md) before publishing.

The public repository and hosted website have different publication boundaries. Project documentation may be publicly readable in the repository even when it is not hosted on the website. Keep credentials, private operational material, local backups, and generated working artifacts outside both publication surfaces.
