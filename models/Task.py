from datetime import datetime
import uuid
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, func
from sqlalchemy.orm import relationship
from db.database import Base


class Task(Base):
    __tablename__ = "task"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    task_name = Column(String, nullable=False)
    desc = Column(String, nullable=True)
    deadline = Column(DateTime, nullable=False)
    is_delete = Column(Boolean, default=False, nullable=False)
    is_to_send = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.now, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.datetime.now,
        onupdate=datetime.datetime.now,
        nullable=False,
    )

    category_id = Column(String, ForeignKey("category.id"), nullable=False)
    category = relationship("Category", back_populates="tasks")

    def __repr__(self):
        return f"<Task(id='{self.id}', task_name='{self.task_name}', deadline='{self.deadline}')>"
