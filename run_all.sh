#!/usr/bin/env bash
# Rebuilds everything from scratch: data -> clean -> verify -> charts -> dashboard -> PDF
set -euo pipefail
cd "$(dirname "$0")"
python -c "import pandas, numpy, matplotlib, reportlab" 2>/dev/null || pip install -q -r requirements.txt
python python/01_generate_data.py
python python/02_clean_data.py
python python/03_verify_and_analyse.py
python python/04_charts.py
python python/05_build_dashboard.py
python python/06_make_pdf.py
echo "Done. Open dashboard/helpdesk_dashboard.html and report/Project27_Report.pdf"
