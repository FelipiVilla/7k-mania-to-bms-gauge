from analysis import analyse
from replay_watcher import ReplayAdded
from config import load_config
from database import create_db

if __name__ == "__main__":

    cfg = load_config()
    replay_path = cfg.replays_dir
    
    if not cfg.db_path.exists():
        create_db()
    
    print("db pass")
    ReplayAdded(replay_path, analyse)

