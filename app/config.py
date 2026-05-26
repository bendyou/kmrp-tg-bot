from pydantic_settings import BaseSettings
from typing import Dict, List


class Settings(BaseSettings):
    BOT_TOKEN: str
    DATABASE_URL: str
    REDIS_URL: str = "redis://localhost:6379/0"
    ADMIN_IDS: List[int] = []
    WEBHOOK_URL: str = ""
    WEBHOOK_SECRET: str = ""
    LOG_LEVEL: str = "INFO"
    RATE_LIMIT_SECONDS: float = 0.5

    THRESHOLDS: Dict = {
        "weak_threshold": 4,
        "uneven_diff": 4,
        "avg_low": 1.2,
        "avg_medium_high": 1.8,
        "max_weak_blocks_display": 3,
        "max_cta_buttons": 3,
        "max_focus_blocks": 3,
        "critical_impact": {
            "2_4": "max_medium",
            "4_7": "force_low",
            "7_12": "force_low",
            "12_18": "force_low",
        },
        "parent_score_threshold": 7,
    }

    CRITICAL_BLOCKS: Dict[str, List[str]] = {
        "2_4": ["communication"],
        "4_7": ["communication", "behavior"],
        "7_12": ["communication", "behavior"],
        "12_18": ["communication", "selfcare"],
        "18_25": ["communication", "selfcare"],
    }

    BLOCK_PRIORITY: List[str] = [
        "communication", "behavior", "selfcare",
        "emotions", "sensory", "medical", "parent",
    ]

    CTA_BLOCK_MAPPING: Dict[str, str] = {
        "communication": "communication",
        "selfcare": "selfcare",
        "parent": "parent",
        "medical": "medical",
    }

    class Config:
        env_file = ".env"


settings = Settings()
