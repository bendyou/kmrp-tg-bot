from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.calculator import CalculationResult
from app.db.repository import TemplateRepository, CTAButtonRepository


class ResultBuilder:
    def __init__(self, session: AsyncSession):
        self.template_repo = TemplateRepository(session)
        self.cta_repo = CTAButtonRepository(session)

    async def build(
        self,
        calc: CalculationResult,
        scores: dict,
        speech_level: Optional[int],
        age_code: str,
    ) -> tuple[str, list[dict]]:
        parts = []
        level = calc.result_level or calc.life_model

        parts.append(await self.template_repo.get(f"intro_{level}", age_code))
        result_key = f"life_{calc.life_model}" if calc.life_model else f"result_{calc.result_level}"
        parts.append(await self.template_repo.get(result_key, age_code))

        if calc.uneven_profile:
            parts.append(await self.template_repo.get("uneven_text", age_code))

        if calc.critical_block_flag:
            parts.append(await self.template_repo.get(f"critical_guidance_{age_code}", age_code))

        focus_blocks = calc.weak_blocks or []
        for block in focus_blocks[:3]:
            score = scores.get(block, 0)
            rec_level = "low" if score <= 4 else ("mid" if score <= 7 else "high")
            parts.append(await self.template_repo.get(f"{block}_{rec_level}", age_code))

        if speech_level is not None and (speech_level <= 3 or "communication" in focus_blocks):
            key = "speech_0_1" if speech_level <= 1 else ("speech_2_3" if speech_level <= 3 else "speech_4_5")
            parts.append(await self.template_repo.get(key, age_code))

        parent_score = scores.get("parent", 10)
        parent_shown = parent_score <= 7 and "parent" not in focus_blocks
        if parent_shown:
            key = "parent_0_4" if parent_score <= 4 else ("parent_5_7" if parent_score <= 7 else "parent_8_10")
            parts.append(await self.template_repo.get(key, age_code))

        parts.append(await self.template_repo.get("next_step", age_code))

        cta_blocks = list(focus_blocks)
        if parent_shown and "parent" not in cta_blocks:
            cta_blocks.append("parent")
        if not cta_blocks:
            cta_blocks = ["communication", "parent"]
        cta_buttons = await self.cta_repo.get_for_blocks(cta_blocks, level)
        result_text = "\n\n".join(p for p in parts if p)
        return result_text, cta_buttons
