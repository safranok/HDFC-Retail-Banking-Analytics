# HDFC Retail Banking Analytics

Student: To be completed by student  
Course/Batch: To be completed by student

## Project Question
Which customers may leave, which loans may default, and what should the bank prioritize?

## About
Classroom project using synthetic training data. It is not real HDFC Bank data and does not describe real customers. Results are for learning only and should not be used for real banking decisions.

## Repository Structure
- `data/raw/` and `data/processed/`: local datasets and derived files; ignored by Git.
- `sql/setup/`: database setup scripts.
- `sql/practice/`: analysis queries and practice SQL.
- `backups/`: local database backups; ignored by Git.
- `notebooks/`: reproducible analysis and setup checks.
- `reports/figures/`: exported report visuals.
- `dashboard/`: dashboard application work.
- `StudentName_HDFC_Day1_Repository/`: submission evidence folder (screenshots are added after setup).

## Tools
Python, Git, GitHub, JupyterLab, SQL/MySQL, pandas, NumPy, SciPy, Matplotlib, scikit-learn, SQLAlchemy, PyMySQL, Streamlit, and python-dotenv.

## Setup
From the repository root in Windows Command Prompt:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in local connection details only if needed. Never commit `.env` or credentials. Launch JupyterLab with `jupyter lab` and open `notebooks/00_repository_verification.ipynb` to check the environment.

## Data
Synthetic CSV files are supplied separately and are not committed. Place local inputs under `data/raw/`; generated files belong under `data/processed/`. This repository must not contain real personal, account, or banking data. The task materials also include a synthetic SQLite database for later project work; it is not copied into the Git repository.

## Progress
Day 1: Repository setup and environment verification.
