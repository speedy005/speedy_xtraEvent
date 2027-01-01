set -eu
python3 -B qa/names93.py
python3 -B qa/stock93.py
python3 -B qa/styles93.py
python3 -B qa/sizes92.py
python3 -B qa/menu91.py
python3 -B qa/smart90.py
python3 -B qa/center90.py
python3 -B qa/design90.py
python3 -B qa/audit88.py
python3 -B qa/artwork89.py
python3 -B qa/components89.py
cd "$(dirname "$0")/tests"
for t in check82 widths83 regression83 live82 signal82 receiver83 io83 volume83 dialogs83 menu83 focus83 totals83 preview85 download85 screens83 restart87; do python3 -B "$t.py"; done
