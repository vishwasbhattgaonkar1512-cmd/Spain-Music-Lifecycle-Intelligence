# Final Reproduction Guide

```bash
# 1. Setup environment
python -m venv .venv
pip install -r requirements.txt

# 2. Run pipelines in order
python -m src.preprocessing.pipeline
python -m src.reporting.phase_03_reporting
python -m src.reporting.phase_04_reporting

# 3. Verify tests & compilation
python -m pytest -v
python -m compileall -q src app tests

# 4. Launch dashboard
streamlit run app/main.py
```
