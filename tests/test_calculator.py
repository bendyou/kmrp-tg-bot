import pytest
from app.services.calculator import Calculator

SCORE_BLOCKS = ["communication", "behavior", "emotions", "selfcare", "sensory", "medical", "parent"]


@pytest.fixture
def calc():
    return Calculator()


def zeros():
    return {b: 0 for b in SCORE_BLOCKS}


def maxes():
    return {b: 10 for b in SCORE_BLOCKS}


class TestCalculator:
    def test_all_zeros_is_low(self, calc):
        result = calc.calculate(zeros(), 0, "4_7")
        assert result.average_score == 0.0
        assert result.result_level == "low"
        assert result.critical_block_flag is True

    def test_all_max_is_high(self, calc):
        result = calc.calculate(maxes(), 5, "4_7")
        assert result.average_score == 2.0
        assert result.result_level == "high"
        assert result.weak_blocks == []

    def test_critical_block_forces_low(self, calc):
        scores = maxes()
        scores["communication"] = 4
        result = calc.calculate(scores, 3, "4_7")
        assert result.critical_block_flag is True
        assert result.result_level == "low"

    def test_critical_block_max_medium_for_2_4(self, calc):
        scores = maxes()
        scores["communication"] = 4
        result = calc.calculate(scores, 3, "2_4")
        assert result.result_level == "medium"

    def test_life_model_supported_low_communication(self, calc):
        scores = maxes()
        scores["communication"] = 3
        result = calc.calculate(scores, 4, "18_25")
        assert result.life_model == "supported"

    def test_life_model_supported_low_selfcare(self, calc):
        scores = maxes()
        scores["selfcare"] = 4
        result = calc.calculate(scores, 5, "18_25")
        assert result.life_model == "supported"

    def test_life_model_independent(self, calc):
        result = calc.calculate(maxes(), 5, "18_25")
        assert result.life_model == "independent"

    def test_uneven_profile_detected(self, calc):
        scores = {b: 6 for b in SCORE_BLOCKS}
        scores["communication"] = 10
        scores["parent"] = 5
        result = calc.calculate(scores, 3, "7_12")
        assert result.uneven_profile is True

    def test_uneven_profile_not_detected(self, calc):
        scores = {b: 7 for b in SCORE_BLOCKS}
        result = calc.calculate(scores, 3, "7_12")
        assert result.uneven_profile is False

    def test_weak_blocks_priority_order(self, calc):
        scores = {b: 3 for b in SCORE_BLOCKS}
        result = calc.calculate(scores, 1, "4_7")
        assert result.weak_blocks[0] == "communication"
        assert result.weak_blocks[1] == "behavior"
        assert len(result.weak_blocks) == 3

    def test_average_score_calculation_low(self, calc):
        scores = {b: 5 for b in SCORE_BLOCKS}
        result = calc.calculate(scores, 3, "7_12")
        assert result.total_score == 35
        assert result.average_score == 1.0
        assert result.result_level == "low"  # 1.0 <= avg_low threshold 1.2

    def test_average_score_calculation_medium(self, calc):
        scores = {b: 7 for b in SCORE_BLOCKS}  # avg = 49/35 = 1.4
        result = calc.calculate(scores, 3, "7_12")
        assert result.total_score == 49
        assert result.average_score == round(49 / 35, 2)
        assert result.result_level == "medium"

    def test_weak_blocks_threshold(self, calc):
        scores = maxes()
        scores["emotions"] = 4
        result = calc.calculate(scores, 5, "7_12")
        assert "emotions" in result.weak_blocks

    def test_no_weak_blocks_above_threshold(self, calc):
        scores = {b: 5 for b in SCORE_BLOCKS}
        result = calc.calculate(scores, 3, "7_12")
        assert result.weak_blocks == []
