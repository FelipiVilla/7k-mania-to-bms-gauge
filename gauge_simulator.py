from dataclasses import dataclass
from enum import IntEnum
from beatmap_parser import BeatmapData


class Judgment(IntEnum):
    GREAT = 0  
    GOOD = 1  
    BAD = 2   
    POOR = 3   


@dataclass
class GaugeResult:
    easy_hp: float
    easy_clear: bool
    normal_hp: float
    normal_clear: bool
    hard_hp: float
    hard_clear: bool
    exhard_hp: float
    exhard_clear: bool


def simulate_bms_gauges(replay, beatmap: BeatmapData) -> GaugeResult:

    ## This has a limitation of not bitmasking the inputs so it doesnt take into consideration input order for hp bar only final results
    ## this limitation can cause irregularities especially in higher difficulty clears, it will be fixed in future versions of this project
    ## it is made this way more or less to test the rest of the project and a for personal use

    total_notes = max(1, len(beatmap.hit_objects))

    ## TOTAL formula from BMS Calculator
    total_value = max(260.0, (7.605 * total_notes) / (0.01 * total_notes + 6.5))
    gain_normal = total_value / total_notes

    greats = replay.count_geki + replay.count_300
    goods = replay.count_katu
    bads = replay.count_100 + replay.count_50
    poors = replay.count_miss

    total_hits = greats + goods
    total_errors = bads + poors

    easy_hp = 20.0
    normal_hp = 20.0
    hard_hp = 100.0
    exhard_hp = 100.0
    hard_alive = True
    exhard_alive = True

    def apply_judgment(j: int) -> None:
        nonlocal easy_hp, normal_hp, hard_hp, exhard_hp, hard_alive, exhard_alive

        if j == Judgment.GREAT:
            easy_hp = min(100.0, easy_hp + gain_normal * 1.2)
            normal_hp = min(100.0, normal_hp + gain_normal)
            if hard_alive:
                hard_hp = min(100.0, hard_hp + 0.16)
            if exhard_alive:
                exhard_hp = min(100.0, exhard_hp + 0.16)

        elif j == Judgment.GOOD:
            easy_hp = min(100.0, easy_hp + gain_normal * 0.6)
            normal_hp = min(100.0, normal_hp + gain_normal * 0.5)

        elif j == Judgment.BAD:
            easy_hp = max(2.0, easy_hp - 1.6)
            normal_hp = max(2.0, normal_hp - 2.0)
            if hard_alive:
                dmg = 5.0 * (0.5 if hard_hp <= 30.0 else 1.0)
                hard_hp = max(0.0, hard_hp - dmg)
                if hard_hp == 0.0:
                    hard_alive = False
            if exhard_alive:
                exhard_hp = max(0.0, exhard_hp - 10.0)
                if exhard_hp == 0.0:
                    exhard_alive = False

        elif j == Judgment.POOR:
            easy_hp = max(2.0, easy_hp - 4.8)
            normal_hp = max(2.0, normal_hp - 6.0)
            if hard_alive:
                dmg = 9.0 * (0.5 if hard_hp <= 30.0 else 1.0)
                hard_hp = max(0.0, hard_hp - dmg)
                if hard_hp == 0.0:
                    hard_alive = False
            if exhard_alive:
                exhard_hp = max(0.0, exhard_hp - 18.0)
                if exhard_hp == 0.0:
                    exhard_alive = False


    ## this is the part that makes it not bitmasked, the goods greats and other variables are added in a uniform faction and not in the way it actually happened in the replay
    step = max(1, total_hits // max(1, total_errors))
    errors_applied = 0

    for i in range(1, total_hits + 1):
        apply_judgment(Judgment.GREAT if i <= greats else Judgment.GOOD)

        if errors_applied < total_errors and i % step == 0:
            apply_judgment(Judgment.BAD if errors_applied < bads else Judgment.POOR)
            errors_applied += 1

    while errors_applied < total_errors:
        apply_judgment(Judgment.BAD if errors_applied < bads else Judgment.POOR)
        errors_applied += 1

    return GaugeResult(
        easy_hp=round(easy_hp, 1),
        easy_clear=easy_hp >= 80.0,
        normal_hp=round(normal_hp, 1),
        normal_clear=normal_hp >= 80.0,
        hard_hp=round(hard_hp, 1),
        hard_clear=hard_alive,
        exhard_hp=round(exhard_hp, 1),
        exhard_clear=exhard_alive,
    )