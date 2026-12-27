#!/usr/bin/env bash
# The acceptance check for this repo. Workers, reviewers and CI all run this script.
# It does not start Unreal. Editor checks are listed per milestone in docs/PLAN.md.
set -eu
cd "$(dirname "$0")/.."
python3 scripts/check_repo.py

# The power rules have no Unreal in them, so any C++ compiler can test them.
bin="$(mktemp -d)"
trap 'rm -rf "$bin"' EXIT
c++ -std=c++20 -Wall -Wextra -Werror tests/power_grid_test.cpp -o "$bin/power_grid_test"
"$bin/power_grid_test"
echo "accept: ok"
