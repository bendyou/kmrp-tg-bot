from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Question
from app.db.repository import AgeRepository, BlockRepository, QuestionRepository


class QuestionService:
    _cache: dict = {}

    async def get_questions(
        self, session: AsyncSession, age_code: str, block_code: str
    ) -> list[Question]:
        key = (age_code, block_code)
        if key in self._cache:
            return self._cache[key]

        age = await AgeRepository(session).get_by_code(age_code)
        if not age:
            return []

        block = await BlockRepository(session).get_by_age_and_code(age.id, block_code)
        if not block:
            return []

        questions = await QuestionRepository(session).get_questions_with_options(block.id)
        self._cache[key] = questions
        return questions

    def invalidate_cache(self):
        self._cache.clear()


question_service = QuestionService()
