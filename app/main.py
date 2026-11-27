"""Handwritten prescription transcription with Gemma 4: interface.

Start with:   streamlit run app/main.py
Everything runs locally; the interface makes no network requests of its own.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

st.set_page_config(page_title="Prescription transcription with Gemma 4", layout="wide")

PAGES = Path(__file__).parent / "pages"
navigation = st.navigation({
    "Setup": [
        st.Page(PAGES / "hardware_status.py", title="1. Hardware and environment", default=True),
        st.Page(PAGES / "model_management.py", title="2. Model management"),
    ],
    "Experiments": [
        st.Page(PAGES / "new_experiment.py", title="3. New experiment"),
        st.Page(PAGES / "results.py", title="4. Results"),
        st.Page(PAGES / "history.py", title="5. Experiment history"),
    ],
})
with st.sidebar:
    st.caption("Zero-shot: original image + fixed prompt. "
               "No OCR, retrieval, catalogue or automatic correction.")
navigation.run()
