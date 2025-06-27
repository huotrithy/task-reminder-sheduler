from datetime import datetime
import cuid
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from db.database import Base


class Task(Base):
    __tablename__ = "task"

    id = Column(String, primary_key=True, default=cuid.cuid)
    task_name = Column(String, nullable=False)
    desc = Column(String, nullable=True)
    deadline = Column(DateTime, nullable=False)
    is_delete = Column(Boolean, default=False, nullable=False)
    is_to_send = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=False,
    )

    category_id = Column(String, ForeignKey("category.id"), nullable=False)
    category = relationship("Category", back_populates="tasks")

    notification_history = relationship("NotificationHistory", back_populates="task")

    def __repr__(self):
        return f"<Task(id='{self.id}', task_name='{self.task_name}', deadline='{self.deadline}')>"
