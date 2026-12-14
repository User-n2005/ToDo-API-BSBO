
from datetime import timezone
from sqlalchemy import ForeignKey, Column, Integer, Text, Boolean, Date, DateTime, func
from .base import Base
from utils import calculate_days_until_deadline


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=True)
    title = Column(Text, nullable=False)
    description = Column(Text)
    is_important = Column(Boolean, nullable=False, default=False)
    is_urgent = Column(Boolean, nullable=False, default=False)
    quadrant = Column(Text, nullable=False, default="Q4")
    deadline_at = Column(Date, nullable=True)
    completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))

    @property
    def days_remaining(self):
        return calculate_days_until_deadline(self.deadline_at)

    @property
    def days_until_deadline(self):
        return self.days_remaining

    @property
    def status_message(self):
        if self.deadline_at is None:
            return "Дедлайн не установлен"

        if self.completed:
            if self.completed_at is None:
                return "Дата завершения неизвестна"

            completed_date = self.completed_at.astimezone(timezone.utc).date()

            if completed_date <= self.deadline_at:
                return "Задача завершена в срок"

            return "Задача завершена с опозданием"

        if self.days_remaining < 0:
            return "Задача просрочена"

        if self.days_remaining == 0:
            return "Дедлайн сегодня"

        return "Все идет по плану"

