from typing import Optional
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.db.models import (
    Age, Block, Question, Option, CompletedResult, Admin, TextTemplate, CTAButton
)


class AgeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_code(self, code: str) -> Optional[Age]:
        result = await self.session.execute(select(Age).where(Age.code == code))
        return result.scalar_one_or_none()


class BlockRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_blocks_for_age(self, age_id: int) -> list[Block]:
        result = await self.session.execute(
            select(Block).where(Block.age_id == age_id).order_by(Block.order_num)
        )
        return list(result.scalars().all())

    async def get_by_age_and_code(self, age_id: int, code: str) -> Optional[Block]:
        result = await self.session.execute(
            select(Block).where(Block.age_id == age_id, Block.code == code)
        )
        return result.scalar_one_or_none()


class QuestionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_questions_with_options(self, block_id: int) -> list[Question]:
        result = await self.session.execute(
            select(Question)
            .where(Question.block_id == block_id)
            .options(selectinload(Question.options))
            .order_by(Question.order_num)
        )
        return list(result.scalars().all())


class ResultRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, result: CompletedResult) -> CompletedResult:
        self.session.add(result)
        await self.session.commit()
        await self.session.refresh(result)
        return result

    async def get_last(self, limit: int = 10) -> list[CompletedResult]:
        result = await self.session.execute(
            select(CompletedResult).order_by(desc(CompletedResult.created_at)).limit(limit)
        )
        return list(result.scalars().all())

    async def get_latest_by_user(self, user_id: int) -> Optional[CompletedResult]:
        result = await self.session.execute(
            select(CompletedResult)
            .where(CompletedResult.user_id == user_id)
            .order_by(desc(CompletedResult.created_at))
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_stats(self) -> dict:
        total = await self.session.scalar(select(func.count(CompletedResult.id)))

        by_age_rows = await self.session.execute(
            select(CompletedResult.age_code, func.count(CompletedResult.id))
            .group_by(CompletedResult.age_code)
        )
        by_age = {row[0]: row[1] for row in by_age_rows}

        by_level_rows = await self.session.execute(
            select(
                func.coalesce(CompletedResult.result_level, CompletedResult.life_model),
                func.count(CompletedResult.id),
            ).group_by(
                func.coalesce(CompletedResult.result_level, CompletedResult.life_model)
            )
        )
        by_level = {row[0]: row[1] for row in by_level_rows}

        return {"total": total, "by_age": by_age, "by_level": by_level}


class AdminRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, user_id: int) -> Optional[Admin]:
        return await self.session.get(Admin, user_id)

    async def get_all_active(self) -> list[Admin]:
        result = await self.session.execute(
            select(Admin).where(Admin.is_active == True)
        )
        return list(result.scalars().all())


class TemplateRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, key: str, age_code: Optional[str] = None) -> Optional[str]:
        if age_code:
            age_result = await self.session.execute(
                select(Age).where(Age.code == age_code)
            )
            age = age_result.scalar_one_or_none()
            if age:
                result = await self.session.execute(
                    select(TextTemplate).where(
                        TextTemplate.template_key == key,
                        TextTemplate.age_id == age.id,
                    )
                )
                tmpl = result.scalar_one_or_none()
                if tmpl:
                    return tmpl.content

        result = await self.session.execute(
            select(TextTemplate).where(
                TextTemplate.template_key == key,
                TextTemplate.age_id == None,
            )
        )
        tmpl = result.scalar_one_or_none()
        return tmpl.content if tmpl else f"[{key}]"


class CTAButtonRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_for_blocks(self, block_codes: list[str], level: Optional[str]) -> list[dict]:
        result = await self.session.execute(
            select(CTAButton)
            .where(CTAButton.block_code.in_(block_codes))
            .order_by(CTAButton.priority.desc())
        )
        buttons = list(result.scalars().all())
        seen = set()
        unique = []
        for btn in buttons:
            if btn.block_code not in seen:
                seen.add(btn.block_code)
                unique.append({"label": btn.label, "url": btn.url, "callback_data": btn.callback_data})
        return unique[:3]
