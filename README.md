# 7K Mania to BMS Gauge Analyzer

> **Status: Work in Progress (WIP)** — Core MVP (event-driven replay watcher, incremental SQLite beatmap indexing, `.osu` parser, and proportional IIDX/BMS gauge simulation) is functional. Frame-by-frame temporal input matching is planned for v1.1.

An automated telemetry analyzer for **osu!mania** replays (`.osr`) that simulates **Beatmania IIDX / BMS** life gauges (**Easy**, **Normal**, **Hard**, and **EX-Hard**) to evaluate whether a play meets clear conditions across different gauge styles.



## Overview & Motivation

While **osu!mania** evaluates performance primarily through accuracy percentage and score, **Beatmania IIDX / BMS** relies on survival-based HP curves with distinct recovery and damage rules (such as the Hard Gauge's 50% damage mitigation below 30% HP, or EX-Hard's strict depletion).

This tool bridges both systems by automatically monitoring new osu!stable replays in real time, cross-referencing them with local beatmap metadata, simulating all four BMS gauge curves, and persisting session history in a relational SQLite database.



## Architecture & Data Pipeline

```text
[osu! Replays Folder]
        │ (watchdog file creation event)
        ▼
[replay_watcher.py] ──► Parses .osr metadata & judgment counts (osrparse)
        │
        ▼
[database.py (SQLite)] ─► O(1) MD5 beatmap lookup + mtime incremental fallback
        │
        ▼
[beatmap_parser.py] ───► Extracts key count, OD, and HitObjects from .osu
        │
        ▼
[gauge_simulator.py] ──► Simulates Easy, Normal, Hard & EX-Hard gauges
        │
        ▼
[database.py (SQLite)] ─► Stores clear results & HP metrics in replay_analyses
```



## Key Features

- **Event-Driven Replay Monitoring:** Uses `watchdog` to automatically detect newly saved `.osr` files in the osu!stable `Replays/` directory.
- **Incremental SQLite Indexing:** Indexes large local beatmap libraries (`Songs/`) via MD5 hashes and file modification timestamps (`mtime`), featuring an on-demand fallback that scans only newly added folders without re-indexing the entire library.
- **Custom `.osu` Beatmap Parser:** Extracts `CircleSize` (key mode), `OverallDifficulty`, and `HitObjects` (including bitwise Long Note detection).
- **Multi-Gauge BMS Simulation:** Evaluates clear conditions across four rulesets using BMS `TOTAL` scaling:
  - **Easy Gauge:** Starts at 20%, reduced damage penalty, clears at $\ge 80\%$.
  - **Normal Gauge:** Starts at 20%, standard recovery/damage, clears at $\ge 80\%$.
  - **Hard Gauge:** Starts at 100%, fails immediately at $0\%$, includes survival damage halving below $30\%$ HP.
  - **EX-Hard Gauge:** Starts at 100%, doubled damage penalty without low-HP mitigation, fails at $0\%$.
- **Relational Persistence:** Stores analyzed replays in SQLite linked via foreign keys (`replay_analyses` $\rightarrow$ `maps`) for historical tracking.



## Tech Stack

- **Language:** Python 3.12+
- **Libraries:** `osrparse`, `watchdog`, `python-dotenv`
- **Database:** SQLite3 (relational schema with indexed MD5 lookups and foreign key constraints)



## Project Structure

```text
7k-mania-to-bms-gauge/
├── main.py               # Entry point: initializes DB sync and starts the file watcher
├── config.py             # Environment configuration loader (.env validation)
├── database.py           # SQLite schema, incremental MD5 indexing, and replay persistence
├── replay_watcher.py     # Watchdog event handler for new .osr files
├── analysis.py           # Pipeline orchestrator connecting replay, beatmap, and simulator
├── beatmap_parser.py     # Lightweight .osu file parser for mania metadata and hit objects
├── gauge_simulator.py    # State-machine simulator for Easy, Normal, Hard, and EX-Hard gauges
├── .env.example          # Template for local environment variables
└── requirements.txt      # Project dependencies
```



## Setup & Usage

1. **Clone the repository:**
   ```bash
   git clone https://github.com/FelipiVilla/7k-mania-to-bms-gauge.git
   cd 7k-mania-to-bms-gauge
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/macOS
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your osu!stable path:**
   Copy `.env.example` to `.env` and set your local osu! directory:
   ```env
   OSU_PATH=C:\Users\USERNAME\AppData\Local\osu!
   ```

5. **Run the analyzer:**
   ```bash
   python main.py
   ```
   *(Note: The initial beatmap index build may take a few minutes depending on library size and drive speed; subsequent runs sync incrementally in seconds.)*

6. **Get the replay**
   ```
   Simply open the replay and press f2. The result will show in terminal
   and it will be added to the db
   ```



## Roadmap

- [x] **v1.0 (Current MVP):** Real-time `.osr` watcher, incremental SQLite hash index, `.osu` parser, deterministic proportional gauge simulation, and SQLite result logging.
- [ ] **v1.1 (Frame-by-Frame Replay Engine):** Decode bitmask keypress events from `.osr` replay frames and match them against exact `.osu` note timestamps using OD-based hit windows for exact chronological HP curves.
- [ ] **v1.2 (Long Note Release Windows):** Support separate head/tail judgment evaluation for osu!mania Long Notes.
- [ ] **v2.0 (REST API & Dashboard):** Expose analysis history and clear statistics via FastAPI endpoints with HP curve visualization.
- [ ] **v3.0 Lazer port** Make the software work with lazer replays.
