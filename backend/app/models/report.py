from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from app.db.base import Base

class Report(Base):
    __tablename__ = "reports"
    __table_args__ = (
        Index("idx_report_user", "user_id"),
        Index("idx_report_created", "created_at"),
    )

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="SET NULL"), nullable=True)
    
    status = Column(String, default="pending")  # pending, in_progress, completed, failed
    final_score = Column(Float, nullable=True)
    severity_breakdown = Column(JSON, default={})
    summary = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    agent_results = relationship("AgentResult", back_populates="report", cascade="all, delete-orphan")
    user = relationship("User", foreign_keys=[user_id])
    repository = relationship("Repository", foreign_keys=[repository_id])
