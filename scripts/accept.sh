#!/usr/bin/env bash
# The acceptance check for this repo. Workers, reviewers and CI all run this script.
# It does not start Unreal. Editor checks are listed per milestone in docs/PLAN.md.
set -eu
cd "$(dirname "$0")/.."
python3 scripts/check_repo.py
echo "accept: ok"
