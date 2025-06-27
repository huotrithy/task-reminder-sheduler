from datetime import datetime
import cuid
from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from db.database import Base


class NotificationHistory(Base):
    __tablename__ = "notification_history"

    id = Column(String, primary_key=True, default=cuid.cuid)
    task_name = Column(String, nullable=False)
    deadline = Column(DateTime, nullable=False)
    category_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)

    task_id = Column(String, ForeignKey("task.id"), nullable=False)
    task = relationship("Task", back_populates="notification_history")
    
    def __repr__(self):
        return f"<NotificationHistory(id='{self.id}', task_name='{self.task_name}', send_on='{self.created_at}')>"
