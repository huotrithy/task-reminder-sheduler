import uuid
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, func
from sqlalchemy.orm import relationship
from db.database import Base


class Category(Base):
    __tablename__ = "category"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    category_name = Column(String, nullable=False)
    is_delete = Column(Boolean, default=False, nullable=False)

    user_id = Column(String, ForeignKey("user.id"), nullable=False)
    user = relationship("User", back_populates="categories")

    tasks = relationship("Task", back_populates="category")

    def __repr__(self):
        return f"<Category(id='{self.id}', category_name='{self.category_name}')>"
