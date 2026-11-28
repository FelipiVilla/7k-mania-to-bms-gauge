from osrparse import Replay, GameMode
from pathlib import Path
from beatmap_parser import replay_to_beatmap
from gauge_simulator import GaugeResult, simulate_bms_gauges


def analyse(path:Path):
    replay = Replay.from_path(path)

    if(replay.mode == GameMode.MANIA):

        beatmap = replay_to_beatmap(replay)
        results = simulate_bms_gauges(replay,beatmap)
        print(results)

        

        

        
    


