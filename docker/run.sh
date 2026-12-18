#! /bin/bash
#
# Entrypoint for the TCASVS document builder image.
# Invoked by the root Makefile / CI with the source tree mounted at /data
# and this scripts directory mounted at /scripts.
#
set -e

if [ -n "$LANGS" ]; then
  export SELECTED_LANGS="$LANGS"
fi

case "$TARGET" in
  verify)
    make verify
    ;;
  clean)
    make clean
    ;;
  5.0 | "")
    make "${FORMATS:-all}"
    ;;
  *)
    make "${FORMATS:-all}"
    ;;
esac
