# Real-Time Transaction Anomaly Monitor

Project 3 of 10 data projects. Synthetic transaction feed (seed 42) scored for amount outliers (per-account z-score), velocity bursts, impossible travel, and night high-value transactions. Outputs: `output/alerts.csv`, `output/dashboard.html`, SQLite `output/anomaly.db`. Run: `python3 src/pipeline.py` · Tests: `pytest -q`
