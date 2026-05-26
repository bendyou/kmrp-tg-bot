from aiogram.fsm.state import State, StatesGroup


class SurveyStates(StatesGroup):
    waiting_for_age = State()
    intro_shown = State()

    block_communication = State()
    block_speech = State()
    block_behavior = State()
    block_emotions = State()
    block_selfcare = State()
    block_sensory = State()
    block_medical = State()
    block_parent = State()

    result_shown = State()


BLOCK_STATE_MAP = {
    "communication": SurveyStates.block_communication,
    "speech":        SurveyStates.block_speech,
    "behavior":      SurveyStates.block_behavior,
    "emotions":      SurveyStates.block_emotions,
    "selfcare":      SurveyStates.block_selfcare,
    "sensory":       SurveyStates.block_sensory,
    "medical":       SurveyStates.block_medical,
    "parent":        SurveyStates.block_parent,
}
