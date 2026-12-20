# SMLI Research Reproducibility Guide
```bash
pip install -r requirements.txt
python -m src.preprocessing.pipeline
python -m src.reporting.phase_03_reporting
python -m src.reporting.phase_04_reporting
python -m src.reporting.generate_paper_figures
python -m pytest -v
```
