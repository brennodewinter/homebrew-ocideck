#!/usr/bin/env bash
# Keep the release and the PR checks identical.
set -euo pipefail
apt-get update -qq
apt-get install -y --no-install-recommends ruby minisign
python3 -m unittest discover -s scripts -p 'test_*.py'
ruby -c Casks/ocideck.rb
