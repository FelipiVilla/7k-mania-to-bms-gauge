from osrparse import Replay, GameMode
from pathlib import Path
from beatmap_parser import replay_to_beatmap
from gauge_simulator import simulate_bms_gauges, GaugeResult
from database import save_replay

def analyse(path:Path):
    replay = Replay.from_path(path)

    if(replay.mode == GameMode.MANIA):

        beatmap = replay_to_beatmap(replay)
        result = simulate_bms_gauges(replay,beatmap)
        print(beatmap.title)
        print(result)
        save_replay(replay,result)

        

        

        
    


