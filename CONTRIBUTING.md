# Contributing to TCASVS

Thank you for your interest in contributing to the OWASP Thick Client Application Security Verification Standard (TCASVS).

## Getting Started

1. [Join](http://owasp.org/slack/invite) the [OWASP Slack workspace](https://owasp.slack.com) to connect with the community.
2. Review the standard in [`5.0/en/`](5.0/en/) to understand the current state.
3. Check [open issues](https://github.com/OWASP/TCASVS/issues) for tasks that need help.
4. Fork the repository and create a feature branch for your changes.

## How to Contribute

### Proposing New Requirements

1. Open an issue describing the security concern and why it belongs in the TCASVS.
2. Reference real-world attack scenarios or industry standards.
3. Propose a draft requirement following the format below.

### Requirement Format

All requirements must follow the ASVS 5.0.0 format conventions:

```markdown
| # | Description | Level | Source |
|---|-------------|:-----:|--------|
| V{ch}.{sec}.{item} | Verify that... | 1 | New |
```

- **IDs** follow `V{chapter}.{section}.{item}` numbering (e.g., V1.2.3)
- **Descriptions** start with "Verify that..."
- **Level** is the lowest level at which the requirement applies (`1`, `2`, or `3`)
- **Source** records the requirement's origin (`TASVS` for migrated, `New` for added)

### Level Definitions

- **L1** — Baseline: applicable to all thick client applications
- **L2** — Standard: for applications handling sensitive data
- **L3** — Advanced: for applications in hostile environments or high-security contexts

### Change Tracking

When modifying requirements in a PR, include change tags in the PR description:

- `[ADDED]` — New requirement
- `[MODIFIED]` — Wording change to existing requirement
- `[MOVED]` — Requirement moved between sections/chapters
- `[REMOVED]` — Requirement deleted (must include rationale)
- `[LEVEL_CHANGED]` — Level assignment changed

## Pull Request Guidelines

1. Reference the related issue in your PR description.
2. Changes to requirements must include rationale.
3. Do not modify the `archive/` folder (historical reference only).
4. Run markdown lint before submitting (see `.markdownlint.jsonc`).
5. One logical change per PR — don't mix requirement changes with formatting fixes.

## Translations

We welcome community translations of TCASVS 5.0 to make thick client security verification accessible worldwide! Following the [OWASP ASVS translation model](https://github.com/OWASP/ASVS/blob/master/CONTRIBUTING.md#translations), we **only accept Markdown-based translations** (never preformatted Word or PDF files) so every language stays version-controlled, machine-exportable, and structurally verifiable.

### Branching Strategy (`main` vs Static Version Branch)

- The `main` branch is the bleeding-edge English (`5.0/en/`) workspace where ongoing requirement updates occur.
- Translations target the **static `v5.0` release branch**, where `5.0/en/` is frozen at a stable release baseline so translators do not have to chase moving English wording while translating.

### How to Start or Join a Translation

1. **Search open issues first**: Check [translation issues](https://github.com/OWASP/TCASVS/issues?q=is%3Aissue+label%3Atranslation) to see whether a translation for your language or regional variant is already completed or in progress. If an issue exists, comment there to join the team, claim chapters, or volunteer as a peer reviewer.
2. **Open a Translation Tracking Issue**: If your language is not yet listed, open a new issue using the **Translation Proposal / Coordination** template before starting work so other native speakers in the OWASP community can collaborate with you.
3. **Use lowercase BCP-47 locale folder names**: Copy `5.0/en/` to `5.0/<lang>/` on a fork of the `v5.0` branch using a lowercase ISO 639-1 code (for example `es`, `de`, `ja`, `ko`) or a lowercase hyphenated regional tag when regional terminology differs (for example `fr-ca`, `pt-br`, `zh-cn`, `zh-tw`).
4. **Preserve filenames and table invariants**:
   - Keep **exact English filenames** (`0x00-Header.yaml`, `0x01-Frontispiece.md`, `0x10-V1-Architecture-and-Threat-Modeling.md`, etc.).
   - Translate prose, headings (keeping `V1`, `V1.1` prefixes), table headers (`| # | Description | Niveau | Source |`), and the **Description** column only.
   - Keep **ID** (`V1.2.3`), **Level** (`1`, `2`, `3`), and **Source** (`TASVS`, `New`) columns identical to `5.0/en/`, and preserve blank-line positions so automated parity checks pass.
5. **Run automated validation locally**: Before opening a Pull Request, run the validation script from the repository root (uses the Python standard library; no third-party packages required):

   ```bash
   python 5.0/tools/translation_validation/validate_translation.py --translated-folder <lang>
   ```

6. **Open a Pull Request against the `v5.0` branch**: Link your tracking issue in the PR description. Automated CI (`Validate TCASVS Translation`) will verify file completeness, Markdown structure, 1:1 requirement parity, and full PDF/DOCX/export compilation. Once reviewed (ideally with a second native-speaking reviewer), project leaders will merge the translation, add `<lang>` to `5.0/languages.txt`, publish the artifacts, and credit all translators in Appendix C and `README.md`.

## Code of Conduct

All contributors must abide by the [OWASP Code of Conduct](https://owasp.org/www-policy/operational/code-of-conduct).

Thank you for your interest in contributing to an OWASP project. We appreciate your efforts to help us improve and grow our projects.
