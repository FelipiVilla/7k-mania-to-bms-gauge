import hashlib
from pathlib import Path
import sqlite3
import os
from config import load_config
from osrparse import Replay
from gauge_simulator import GaugeResult

def file_to_md5(path:str) -> str:
    md5 = hashlib.md5()
    with open(path, 'rb') as opened_file:
            md5.update(opened_file.read())
    return md5.hexdigest()

def find_osu_files(songs_folder: Path) -> list[str]:
    osu_files = []
    folders_to_visit = [str(songs_folder)]

    while folders_to_visit:
        current_folder = folders_to_visit.pop()
        with os.scandir(current_folder) as entries:
            for entry in entries:
                if entry.is_dir():
                    folders_to_visit.append(entry.path)
                elif entry.name.endswith(".osu"):
                    osu_files.append(entry.path)
    return osu_files

def create_db(folder:Path):
    cfg = load_config()
    con = sqlite3.connect(cfg.db_path)

    con.execute("CREATE TABLE if NOT EXISTS maps" \
        "hash TEXT PRIMARY KEY," \
        "path TEXT NOT NULL," \
        "mtime REAL NOT NULL)")

    con.execute("CREATE TABLE if NOT EXISTS replay_analyses("
        "replay_hash TEXT PRIMARY KEY," \
        "beatmap_hash TEXT NOT NULL," \
        "easy_hp REAL NOT NULL," \
        "easy_clear INTEGER NOT NULL," \
        "normal_hp REAL NOT NULL," \
        "normal_clear INTEGER NOT NULL," \
        "hard_hp REAL NOT NULL," \
        "hard_clear INTEGER NOT NULL," \
        "exhard_hp REAL NOT NULL," \
        "exhard_clear INTEGER NOT NULL," \
        "FOREIGN KEY (beatmap_hash) REFERENCES maps(hash))")

    maps: list[tuple[str, str, float]] = []
    osu_files = find_osu_files(folder)
    for file in osu_files:
        maps.append((file_to_md5(file), file, os.path.getmtime(file)))
        

    con.executemany("INSERT OR REPLACE INTO maps values (?,?,?)", maps )
    
    con.commit()
    con.close()


def save_replay(replay:Replay, result: GaugeResult) -> None:
    cfg = load_config()
    con = sqlite3.connect(cfg.db_path)
    con.execute("PRAGMA foreign_keys = ON;")

    con.execute("INSERT OR REPLACE INTO replay_analyses(" \
    "replay_hash," \
    "beatmap_hash," \
    "easy_hp," \
    "easy_clear," \
    "normal_hp," \
    "normal_clear," \
    "hard_hp," \
    "hard_clear," \
    "exhard_hp," \
    "exhard_clear)" \
    "VALUES (?,?,?,?,?,?,?,?,?,?)",
    (
     replay.replay_hash,
     replay.beatmap_hash,
     result.easy_hp,
     result.easy_clear,
     result.normal_hp,
     result.normal_clear,
     result.hard_hp,
     result.hard_clear,
     result.exhard_hp,
     result.exhard_clear
    ),
    )

    con.commit()
    con.close()





