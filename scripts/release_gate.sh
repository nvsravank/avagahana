#!/usr/bin/env bash
# release_gate.sh vX.Y.Z — may this tag be published? (run by .github/workflows/publish.yml)
#
#   1. The tag names the version every copy in the repository carries (check_version.py).
#   2. The tagged commit is on origin/master.
#   3. That commit's Validate run for the push to master succeeded.
# Needs gh (GH_TOKEN) and a full clone. Exits 1 with the reason.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
tag="${1:?usage: release_gate.sh vX.Y.Z}"
repo="${GITHUB_REPOSITORY:-nvsravank/avagahana}"
sha="$(git rev-parse "$tag^{commit}")"
[ "$(git rev-parse HEAD)" = "$sha" ] || { echo "gate: the checkout is not at $tag"; exit 1; }

line="$(python3 -I scripts/check_version.py "$ROOT")" || { echo "$line"; exit 1; }
[ "$line" = "version: OK ${tag#v}" ] || { echo "gate: tag $tag, but the repository says '$line'"; exit 1; }

git merge-base --is-ancestor "$sha" origin/master || { echo "gate: $sha is not on master"; exit 1; }

result="$(gh run list --repo "$repo" --workflow validate.yml --commit "$sha" --branch master --event push \
  --limit 1 --json status,conclusion --jq '.[0] | "\(.status) \(.conclusion)"')"
[ "$result" = "completed success" ] || {
  echo "gate: Validate on master for $sha is '${result:-missing}', not a success. Re-run this job once it is green."
  exit 1
}
echo "gate: OK $tag $sha"
