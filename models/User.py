import cuid
from sqlalchemy import Column, DateTime, Integer, String, TIMESTAMP, func
from sqlalchemy.dialects.sqlite import DATETIME
from sqlalchemy.orm import relationship
from db.database import Base


class User(Base):
    __tablename__ = "user"

    id = Column(String, primary_key=True, default=cuid.cuid)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    telegram_chat_id = Column(String, nullable=True)
    within_days_to_send = Column(Integer, default=30, nullable=False)
    created_at = Column(String, default=func.now(), nullable=False)
    updated_at = Column(String, default=func.now(), onupdate=func.now(), nullable=False)
    categories = relationship("Category", back_populates="user")

    def __repr__(self):
        return f"<User(id='{self.id}', name='{self.name}', email='{self.email}')>"
