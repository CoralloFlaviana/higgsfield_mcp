#!/bin/bash
# Install the package and run the offline smoke test.
set -e
pip install -e . > /dev/null
python test_server.py
echo
echo "For a live generation: HF_KEY=<id>:<secret> python test_server.py --live"
