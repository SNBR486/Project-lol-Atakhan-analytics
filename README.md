# Class Project – League of Legends Atakhan Analytics

This repository contains the code and data for my **Class project**, which studies high‑ELO _League of Legends_ matches using the official Riot Games API.  
The project builds a pipeline that:

1. Collects match IDs for Challenger / Grandmaster solo‑queue players in NA over a fixed patch window.
2. Downloads full match + timeline JSON for each game.
3. Parses those JSON files into clean, tabular event data.
4. Uses econometric and causal‑inference tools (doubly robust estimators and CATE) to study how different objective decisions affect game outcomes, and visualizes the implied decision lines.

> Note: the `raw/` folder contains the **most fundamental / raw data** – one JSON file per match with both the match metadata and timeline.

## Demo Video

YouTube: https://www.youtube.com/watch?v=RCMx7qsRHpw
---

## 1. Repository structure

At the top level:

- `raw/`  
  Folder where raw JSON from the Riot API are stored. Each file is named `<match_id>.json` and contains:
  - `timeline`: full event timeline
  - `match`: match‑level metadata

- `.env`  
  Environment file that stores the Riot API key:
  ```text
  RIOT_API_KEY=your-api-key-here
  ```

- `build_event.py`  
  Script that reads JSON files from `raw/` and builds processed, tabular data sets (event‑level / match‑level).  
  Typical outputs are the `out_parq*.csv` files described below.

- `build_event_baron_dragon.ipynb`  
  Notebook variant of `build_event.py` used for interactive development and inspection of Baron / Dragon related events.

- `Crawl_data.ini`  
  Configuration file with local paths / options for the data‑collection and processing scripts.

- `Doubly_Robust&CATE&decision_lines.ipynb`  
  **Main analysis notebook.**  
  Contains:
  - Data cleaning and feature construction from the processed CSV files.
  - Doubly robust estimation and CATE (Conditional Average Treatment Effect) analysis.
  - Code that produces the decision‑line plots saved as `decision_lines*.png` / `.html`.

- `get_matches.py`  
  Script that **collects match IDs** from the Riot API. fileciteturn0file0  
  Key behavior:
  - Loads the API key from `.env`.
  - Queries challenger and grandmaster players in `RANKED_SOLO_5x5` on region `na1`.
  - Collects up to `MATCHES_PER_PUUID` ranked matches per player between `PATCH_START_EPOCH` and `PATCH_END_EPOCH`.
  - Deduplicates match IDs and writes them to `match_ids.csv`.

- `get_timeline.py`  
  Script that **downloads full match + timeline JSON** for every ID in `match_ids.csv`. fileciteturn0file1  
  Key behavior:
  - Reads `match_ids.csv`.
  - For each match ID, calls the Riot API for both the match object and the timeline object.
  - Saves a combined JSON file to `raw/<match_id>.json`.
  - Uses asyncio + a semaphore plus the `backoff` library to respect rate limits and retry on transient errors.

- `match_ids.csv`  
  Main list of match IDs collected by `get_matches.py`.

- `match_ids1.csv`  
  Backup / alternative set of match IDs (e.g., older run or different parameters).

- `out_parq.csv`  
  Processed tabular data built from `raw/` JSON – typically a match‑/event‑level panel used in analysis.

- `out_parq_all.csv`  
  Extended version of the processed data including all events / filters used in the final CATE and doubly robust analysis.

- `out_parq_baron.csv`  
  Subset of processed data focusing on Baron‑related states / decisions.

- `Project Description Online.docx`  
  Course project description / assignment prompt (for reference).

- `training.py`  
  Entry script for training models on the processed CSV data (e.g., to estimate win probability or CATE).  
  Check the script for the exact model specification and hyperparameters.

---

## 2. Environment and dependencies

This project uses **Python 3.10+**.

Core packages (install via `pip`):

```bash
pip install riotwatcher pandas python-dotenv backoff tqdm aiohttp async-timeout jupyter
```

You may also need:

- `matplotlib` / `plotly` or similar for plotting.
- `scikit-learn`, `econml`, or other causal‑inference libraries, depending on the models used in the notebook.

> The scripts currently use **absolute Windows paths** (e.g., `C:\Users\...`).  
> If you clone this repository to a different location, update those paths in:
> - `get_timeline.py`
> - any other scripts / notebooks that assume the original local path.

---

## 3. Getting started

1. **Clone or copy this folder** somewhere on your machine.

2. **Create and activate a virtual environment** (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate  # PowerShell / cmd on Windows
   # or: .venv\Scripts\activate
   ```

3. **Install dependencies**:

   ```bash
   pip install riotwatcher pandas python-dotenv backoff tqdm aiohttp async-timeout jupyter
   ```

4. **Set up your Riot API key**:

   - Create a `.env` file (if it does not exist) in the project root:
     ```text
     RIOT_API_KEY=your-api-key-here
     ```

5. **Collect match IDs**:

   ```bash
   python get_matches.py
   ```

   This will create / update `match_ids.csv` with unique match IDs for the chosen patch, queue, and tiers.

6. **Download match timelines and metadata**:

   ```bash
   python get_timeline.py
   ```

   JSON files will appear under `raw/`, one per match.

7. **Build processed tables**:

   ```bash
   python build_event.py
   ```

   After this step, the `out_parq*.csv` files will be updated / created.

8. **Run the main analysis notebook**:

   ```bash
   jupyter notebook
   ```

   Then open `Doubly_Robust&CATE&decision_lines.ipynb` and run all cells to:
   - Clean and transform the processed data.
   - Estimate treatment effects.
   - Generate the decision‑line figures.

---

## 4. Reproducing the main figures

The key figures for the project are:

- `decision_lines.png` – main decision boundary visualization.
- `decision_lines_elder.png` – Elder‑focused variant.
- `decision_line.html` – interactive version viewable in a browser.

These are generated inside `Doubly_Robust&CATE&decision_lines.ipynb`.  
If you modify the data or model, re‑run the relevant cells to regenerate and overwrite these files.

---

## 5. Notes and limitations

- The project is **educational** and built for an undergraduate econometrics / data‑science course.  
  It is **not** an official Riot Games product and is subject to the terms of use of the Riot API.
- Time window, queue type, regions, and tiers are coded directly in `get_matches.py`.  
  To study other patches or regions, edit:
  - `REGION_LOR`, `REGION_ROUTING`
  - `PATCH_START_EPOCH`, `PATCH_END_EPOCH`
  - `MAX_PLAYER`, `MATCHES_PER_PUUID`
- Because of API rate limiting and sampling choices, the data set is **not a complete universe of games**; it is a sample of high‑ELO games around the specified patch window.

---

## 6. How to cite / reference this project

If you need to reference this work (for example, in other class projects), you can cite it informally as:

> Ding C. (2025). *Class Project – League of Legends Match Analytics*. Unpublished course project, Stony Brook University.

---

