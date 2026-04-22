"""
Launcher script for the backend server.
Run this from the ai_models directory. It adds the project root to sys.path
so Python can find the 'backend' package, then starts uvicorn.
"""
import sys
import os
from pathlib import Path

# ── Force NVIDIA RTX over Intel iGPU BEFORE any other import ─────────────────
# CUDA_DEVICE_ORDER=PCI_BUS_ID ensures cuda:0 always maps to the discrete GPU
# (the NVIDIA RTX) rather than whichever device the driver happens to list first.
os.environ.setdefault("CUDA_DEVICE_ORDER", "PCI_BUS_ID")
# Disable oneDNN custom ops that can silently route math to the Intel iGPU via MKL
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
# ─────────────────────────────────────────────────────────────────────────────

# Project root is the parent of the ai_models directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(str(PROJECT_ROOT))

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )
