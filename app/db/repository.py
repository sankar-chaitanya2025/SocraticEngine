from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import AttemptHistory, ProblemTag, User
from app.schemas.routing import TopicAttempt, TopicMastery

class AttemptRepository:
    async def get_or_create_user(self, session: AsyncSession, username: str) -> User:
        result = await session.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        if user is None:
            user = User(username=username)
            session.add(user)
            await session.flush()  # get the id without full commit
        return user

    async def get_or_create_tag(self, session: AsyncSession, tag_name: str) -> ProblemTag:
        result = await session.execute(select(ProblemTag).where(ProblemTag.tag_name == tag_name))
        tag = result.scalar_one_or_none()
        if tag is None:
            tag = ProblemTag(tag_name=tag_name)
            session.add(tag)
            await session.flush()
        return tag

    async def record_attempt(
        self,
        session: AsyncSession,
        user_id: int,
        tag_id: int,
        correct: bool,
        error_category: Optional[str],
        submitted_code: Optional[str],
    ) -> AttemptHistory:
        attempt = AttemptHistory(
            user_id=user_id,
            tag_id=tag_id,
            correct=correct,
            error_category=error_category,
            submitted_code=submitted_code,
        )
        session.add(attempt)
        await session.flush()
        return attempt

    async def get_recent_attempts(
        self,
        session: AsyncSession,
        user_id: int,
        tag_name: str,
        k: int = 8,
    ) -> TopicMastery:
        result = await session.execute(
            select(AttemptHistory)
            .join(ProblemTag, AttemptHistory.tag_id == ProblemTag.id)
            .where(AttemptHistory.user_id == user_id)
            .where(ProblemTag.tag_name == tag_name)
            .order_by(AttemptHistory.created_at.desc())
            .limit(k)
        )
        rows = result.scalars().all()
        # Rows are desc; reverse so oldest-first for rolling_success_rate
        attempts = [
            TopicAttempt(correct=row.correct, timestamp=row.created_at or datetime.now(timezone.utc))
            for row in reversed(rows)
        ]
        return TopicMastery(topic_tag=tag_name, attempts=attempts)

attempt_repository = AttemptRepository()
