#!/bin/bash
# Generate TCASVS output formats for one or more languages.
# Run from the 5.0/ directory.
#
# Usage:
#   ./generate-all.sh                       # build all languages in languages.txt
#   ./generate-all.sh en fr-ca              # build specific language(s)
#   ./generate-all.sh --publish-static fr-ca # also copy outputs to docs_<lang>/ and root PDF (ASVS static branch layout)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PUBLISH_STATIC=0
ARGS=()
for arg in "$@"; do
    if [ "$arg" = "--publish-static" ]; then
        PUBLISH_STATIC=1
    else
        ARGS+=("$arg")
    fi
done

ALLOWED_LANGS=$(tr '\r\n' ' ' < languages.txt | xargs)

if [ ${#ARGS[@]} -gt 0 ]; then
    LANGS="${ARGS[*]}"
else
    LANGS="$ALLOWED_LANGS"
fi

# Verify requested language folders exist
VALIDATED_LANGS=()
for lang in $LANGS; do
    if [ ! -d "./$lang" ]; then
        echo "Error: language directory './$lang' not found."
        exit 1
    fi
    VALIDATED_LANGS+=("$lang")
done

export SELECTED_LANGS="${VALIDATED_LANGS[*]}"

echo "=== TCASVS Document Generation ($SELECTED_LANGS) ==="
echo ""

# Check prerequisites
if ! command -v python3 &>/dev/null; then
    echo "Error: python3 is required. Run tools/install_deps.sh first."
    exit 1
fi

# Always generate structured exports (no pandoc needed)
echo "Generating JSON..."
make json

echo "Generating flat JSON..."
make json_flat

echo "Generating CSV..."
make csv

echo "Generating XML..."
make xml

echo "Generating CycloneDX..."
make cdx_json

# PDF/DOCX require pandoc + LaTeX
if command -v pandoc &>/dev/null; then
    echo "Generating DOCX..."
    make docx

    if command -v xelatex &>/dev/null; then
        echo "Generating PDF..."
        make pdf
    else
        echo "Skipping PDF (xelatex not found). Install texlive-xetex for PDF output."
    fi
else
    echo "Skipping PDF/DOCX (pandoc not found). Install pandoc for document outputs."
fi

echo ""
echo "Verifying outputs..."
make verify

if [ "$PUBLISH_STATIC" -eq 1 ]; then
    for lang in "${VALIDATED_LANGS[@]}"; do
        mkdir -p "./docs_${lang}"
        for ext in json flat.json csv xml cdx.json docx; do
            src="./dist/${lang}/OWASP_Thick_Client_Application_Security_Verification_Standard_5.0.0_${lang}.${ext}"
            if [ -f "$src" ]; then
                cp "$src" "./docs_${lang}/"
            fi
        done
        pdf_src="./dist/${lang}/OWASP_Thick_Client_Application_Security_Verification_Standard_5.0.0_${lang}.pdf"
        if [ -f "$pdf_src" ]; then
            cp "$pdf_src" "./OWASP_Thick_Client_Application_Security_Verification_Standard_5.0.0_${lang}.pdf"
        fi
    done
    echo "Copied static release artifacts to 5.0/docs_<lang>/ and 5.0/."
fi

echo ""
echo "Done. Outputs in 5.0/dist/<lang>/"
