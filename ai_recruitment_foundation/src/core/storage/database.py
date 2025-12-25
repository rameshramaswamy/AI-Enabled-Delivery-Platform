from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime

class Base(DeclarativeBase):
    pass

class CandidateMetadata(Base):
    __tablename__ = 'candidate_metadata'
    id: Mapped[str] = mapped_column(primary_key=True)
    masked_data: Mapped[dict] = mapped_column(JSONB)
    encrypted_uri: Mapped[str] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

class DatabaseManager:
    def __init__(self, db_url: str):
        self.engine = create_async_engine(
            db_url.replace("postgresql://", "postgresql+asyncpg://"),
            pool_size=20,
            max_overflow=10
        )
        self.session_factory = async_sessionmaker(self.engine, expire_on_commit=False)

    async def save_candidate(self, candidate_id: str, masked_data: dict, encrypted_uri: str):
        async with self.session_factory() as session:
            async with session.begin():
                candidate = CandidateMetadata(
                    id=candidate_id, 
                    masked_data=masked_data, 
                    encrypted_uri=encrypted_uri
                )
                await session.merge(candidate)