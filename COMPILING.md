# Compiling the TCASVS

## Using GitHub Actions (Recommended)

The repository includes a GitHub Actions workflow that automatically compiles the standard into PDF format on push and pull requests. This is the recommended approach as it ensures reproducible builds.

## Local Build

### Prerequisites

- Docker (recommended) OR:
  - Pandoc 3.x+
  - LaTeX distribution (texlive-full or equivalent)
  - Python 3.10+

### Using Docker

```bash
cd 5.0
docker run --rm -v "$(pwd):/data" pandoc/extra:latest \
  --defaults=defaults.yaml -o TCASVS_5.0.0_en.pdf
```

### Using Make (Docker-backed, Recommended Locally)

```bash
make 5.0                      # Build all output formats for languages in 5.0/languages.txt
make 5.0 LANGS="en fr-ca"     # Build specific language(s)
make 5.0 FORMATS=pdf          # Build only PDF
make verify                   # Parse-check requirements and validate translations
```

## Output Formats

The build system generates per-language outputs in `5.0/dist/<lang>/`:

- **PDF** — For reading and distribution
- **DOCX** — Editable Word format for review workflows
- **CSV** — For importing into testing tools and spreadsheets
- **JSON / Flat JSON / XML** — For programmatic consumption and tooling integration
- **CycloneDX JSON** — Standards BOM representation for compliance tooling

## Folder Structure

```text
5.0/
├── languages.txt ← Space-separated list of active locale codes (e.g., en fr-ca)
├── en/           ← Canonical English Markdown source files
├── <lang>/       ← Community translations on the static v5.0 branch (e.g., fr-ca/)
├── mappings/     ← ID mapping from old TASVS to TCASVS
├── templates/    ← LaTeX and Word templates for PDF/DOCX generation
└── tools/        ← Build & translation validation scripts (export.py, cyclonedx.py, translation_validation/)
```
