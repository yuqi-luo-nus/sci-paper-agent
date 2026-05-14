#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quick demo runner for the SCI paper generation frontend."""

import subprocess
import sys
import os

os.chdir(r"d:\learning\sci5")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
subprocess.run([
    sys.executable,
    "-m",
    "streamlit",
    "run",
    "scripts/sci_paper_frontend.py",
    "--server.port",
    "8502",
])
