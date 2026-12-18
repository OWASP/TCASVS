# TCASVS Build System
# Generates PDF, DOCX, JSON, CSV, XML, and CycloneDX outputs from source Markdown
# for all languages listed in languages.txt (or overridden via SELECTED_LANGS).

PROJDIR := $(realpath $(CURDIR))
TOOLSDIR := tools
TEMPLATEDIR := templates
BUILDDIR := build
DISTDIR := dist

TARGETNAME := OWASP_Thick_Client_Application_Security_Verification_Standard_5.0.0_

LANGDIRS := $(patsubst %/,%,$(strip $(shell if [ -n "$$SELECTED_LANGS" ]; then echo $$SELECTED_LANGS; else tr '\r\n' ' ' < languages.txt; fi)))

EXPORT_TOOL := $(TOOLSDIR)/export.py
TRANSLATION_VALIDATOR := $(TOOLSDIR)/translation_validation/validate_translation.py

# Pandoc flags
PANDOC_PDF_FLAGS := -f markdown -s -t latex --pdf-engine=xelatex
PANDOC_DOCX_FLAGS := -s -t docx -f markdown --toc --columns 10000 \
	--reference-doc=$(TEMPLATEDIR)/reference.docx

MD_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).md)
PDF_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).pdf)
DOCX_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).docx)
JSON_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).json)
JSON_FLAT_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).flat.json)
CSV_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).csv)
XML_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).xml)
CDX_FILES := $(foreach lang,$(LANGDIRS),$(DISTDIR)/$(lang)/$(TARGETNAME)$(lang).cdx.json)

.PHONY: all md pdf docx json json_flat csv xml cdx_json clean verify

all: md pdf docx json json_flat csv xml cdx_json

define LANG_RULES
SOURCE_FILES_$(1) := $$(sort $$(wildcard $(1)/0x*.md $(1)/0x*.yaml))
BUILD_FILES_$(1) := $$(patsubst $(1)/%,$(BUILDDIR)/$(1)/%,$$(SOURCE_FILES_$(1)))

$(BUILDDIR)/$(1):
	mkdir -p $$@

$(DISTDIR)/$(1):
	mkdir -p $$@

$(BUILDDIR)/$(1)/%.md: $(1)/%.md | $(BUILDDIR)/$(1)
	cp $$< $$@

$(BUILDDIR)/$(1)/%.yaml: $(1)/%.yaml | $(BUILDDIR)/$(1)
	cp $$< $$@

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).md: $$(BUILD_FILES_$(1)) | $(DISTDIR)/$(1)
	pandoc -f gfm -s -t markdown -o $$@ $(BUILDDIR)/$(1)/0x*.md

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).pdf: $$(BUILD_FILES_$(1)) | $(DISTDIR)/$(1)
	pandoc $$(PANDOC_PDF_FLAGS) \
		--include-in-header=$(TEMPLATEDIR)/header-eisvogel.tex \
		-o $$@ --template $(TEMPLATEDIR)/eisvogel.tex \
		$(BUILDDIR)/$(1)/0x*.md $(1)/0x00-Header.yaml

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).docx: $$(BUILD_FILES_$(1)) | $(DISTDIR)/$(1)
	pandoc $$(PANDOC_DOCX_FLAGS) -o $$@ $(BUILDDIR)/$(1)/0x*.md $(1)/0x00-Header.yaml

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).json: $$(SOURCE_FILES_$(1)) | $(DISTDIR)/$(1)
	cd $(PROJDIR) && python3 $(EXPORT_TOOL) --format json --language $(1) > $$@

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).flat.json: $$(SOURCE_FILES_$(1)) | $(DISTDIR)/$(1)
	cd $(PROJDIR) && python3 $(EXPORT_TOOL) --format json_flat --language $(1) > $$@

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).csv: $$(SOURCE_FILES_$(1)) | $(DISTDIR)/$(1)
	cd $(PROJDIR) && python3 $(EXPORT_TOOL) --format csv --language $(1) > $$@

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).xml: $$(SOURCE_FILES_$(1)) | $(DISTDIR)/$(1)
	cd $(PROJDIR) && python3 $(EXPORT_TOOL) --format xml --language $(1) > $$@

$(DISTDIR)/$(1)/$(TARGETNAME)$(1).cdx.json: $$(SOURCE_FILES_$(1)) | $(DISTDIR)/$(1)
	cd $(PROJDIR) && python3 $(EXPORT_TOOL) --format cdx_json --language $(1) > $$@
endef

$(foreach lang,$(LANGDIRS),$(eval $(call LANG_RULES,$(lang))))

md: $(MD_FILES)
pdf: $(PDF_FILES)
docx: $(DOCX_FILES)
json: $(JSON_FILES)
json_flat: $(JSON_FLAT_FILES)
csv: $(CSV_FILES)
xml: $(XML_FILES)
cdx_json: $(CDX_FILES)

# Verification across all selected languages
verify:
	@set -e; \
	for lang in $(LANGDIRS); do \
		echo "Verifying $$lang..."; \
		cd $(PROJDIR) && python3 $(EXPORT_TOOL) --verify-only --format json --language "$$lang"; \
		cd $(PROJDIR) && python3 $(EXPORT_TOOL) --verify-only --format csv --language "$$lang"; \
		if [ "$$lang" != "en" ] && [ -f "$(PROJDIR)/$(TRANSLATION_VALIDATOR)" ]; then \
			cd $(PROJDIR) && python3 $(TRANSLATION_VALIDATOR) --translated-folder "$$lang"; \
		fi; \
	done

# Clean
clean:
	rm -rf $(BUILDDIR) $(DISTDIR)
