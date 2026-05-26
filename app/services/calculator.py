from dataclasses import dataclass
from typing import Optional
from app.config import settings


@dataclass
class CalculationResult:
    total_score: float
    average_score: float
    weak_blocks: list[str]
    critical_block_flag: bool
    uneven_profile: bool
    result_level: Optional[str]
    life_model: Optional[str]


class Calculator:
    def __init__(self):
        self.thresholds = settings.THRESHOLDS
        self.critical_blocks_map = settings.CRITICAL_BLOCKS
        self.block_priority = settings.BLOCK_PRIORITY

    def calculate(self, scores: dict, speech_level: Optional[int], age_code: str) -> CalculationResult:
        total_score = sum(scores.values())
        average_score = total_score / 35

        weak_blocks = self._find_weak_blocks(scores)
        critical_block_flag = self._check_critical(scores, age_code)
        uneven_profile = self._check_uneven(scores)

        result_level = None
        life_model = None

        if age_code == "18_25":
            life_model = self._determine_life_model(scores, average_score)
        else:
            result_level = self._determine_level(average_score, critical_block_flag, age_code)

        return CalculationResult(
            total_score=total_score,
            average_score=round(average_score, 2),
            weak_blocks=weak_blocks,
            critical_block_flag=critical_block_flag,
            uneven_profile=uneven_profile,
            result_level=result_level,
            life_model=life_model,
        )

    def _find_weak_blocks(self, scores: dict) -> list[str]:
        threshold = self.thresholds["weak_threshold"]
        weak = [b for b, s in scores.items() if s <= threshold]
        priority_map = {b: i for i, b in enumerate(self.block_priority)}
        weak.sort(key=lambda b: (scores[b], priority_map.get(b, 99)))
        return weak[:self.thresholds["max_weak_blocks_display"]]

    def _check_critical(self, scores: dict, age_code: str) -> bool:
        critical_blocks = self.critical_blocks_map.get(age_code, [])
        return any(
            scores.get(block, 10) <= self.thresholds["weak_threshold"]
            for block in critical_blocks
        )

    def _check_uneven(self, scores: dict) -> bool:
        vals = list(scores.values())
        return (max(vals) - min(vals)) >= self.thresholds["uneven_diff"]

    def _determine_level(self, avg: float, critical: bool, age_code: str) -> str:
        if avg <= self.thresholds["avg_low"]:
            level = "low"
        elif avg >= self.thresholds["avg_medium_high"]:
            level = "high"
        else:
            level = "medium"

        if critical:
            impact = self.thresholds["critical_impact"].get(age_code, "force_low")
            if impact == "force_low":
                return "low"
            if impact == "max_medium" and level == "high":
                return "medium"

        return level

    def _determine_life_model(self, scores: dict, avg: float) -> str:
        if scores.get("communication", 10) <= 4 or scores.get("selfcare", 10) <= 4:
            return "supported"
        if avg < self.thresholds["avg_medium_high"]:
            return "partial"
        return "independent"
