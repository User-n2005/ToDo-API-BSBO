from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Text, Boolean, Date, DateTime, func
from .base import Base
class Task(Base):
    __tablename__ = 'tasks'
    id = Column(Integer, primary_key=True)
    title = Column(Text, nullable=False)
    description = Column(Text)
    is_important = Column(Boolean, nullable=False, default=False)
    deadline_at = Column(Date, nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    @property
    def days_remaining(self):
        return (self.deadline_at - datetime.now(timezone.utc).date()).days
    @property
    def is_urgent(self):
        return self.days_remaining <= 3
    @property
    def quadrant(self):
        return ('Q1' if self.is_urgent else 'Q2') if self.is_important else ('Q3' if self.is_urgent else 'Q4')
