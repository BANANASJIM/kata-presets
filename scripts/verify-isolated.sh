#!/bin/sh
# Build every recipe where only the system, Kata and this checkout can be seen.
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)
python=$(python -I -c 'import sys; print(sys.executable)')
kata=$("$python" -I -c 'import kata, pathlib; print(pathlib.Path(kata.__file__).resolve().parents[2])')
exec bwrap --unshare-all --die-with-parent --clearenv \
    --ro-bind /usr /usr --ro-bind /etc /etc \
    --ro-bind /lib /lib --ro-bind /lib64 /lib64 --ro-bind /bin /bin \
    --dev /dev --proc /proc --tmpfs /tmp --setenv OPENBLAS_NUM_THREADS 1 --setenv RAYON_NUM_THREADS 2 --setenv HOME /tmp --setenv PATH /usr/bin:/bin \
    --ro-bind "$kata" "$kata" --ro-bind "$root" "$root" --chdir "$root" \
    "$python" -I -B scripts/verify.py --cold-rebuild "$@"
