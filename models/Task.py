from datetime import datetime, timezone
import cuid
from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, func
from sqlalchemy.orm import relationship
from db.database import Base
import pytz


class Task(Base):
    __tablename__ = "task"

    id = Column(String, primary_key=True, default=cuid.cuid)
    task_name = Column(String, nullable=False)
    desc = Column(String, nullable=True)
    deadline = Column(DateTime, nullable=True)
    is_delete = Column(Boolean, default=False, nullable=False)
    is_to_send = Column(Boolean, default=False, nullable=False)

    reminder_deadline = Column(DateTime, nullable=True)
    reminder_period_day = Column(Integer, nullable=True)

    confirm_by = Column(String, nullable=True)
    confirm_by_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(
        DateTime,
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    category_id = Column(String, ForeignKey("category.id"), nullable=False)
    category = relationship("Category", back_populates="tasks")

    notification_history = relationship("NotificationHistory", back_populates="task")

    def __repr__(self):
        return f"<Task(id='{self.id}', task_name='{self.task_name}', deadline='{self.deadline}')>"

    # @property
    # def deadline(self) -> datetime:
    #     phnom_penh_tz = pytz.timezone("Asia/Phnom_Penh")
    #     utc_dt = datetime.fromtimestamp(self.deadline_ms / 1000, tz=timezone.utc)
    #     local_dt = utc_dt.astimezone(phnom_penh_tz)
    #     return local_dt
