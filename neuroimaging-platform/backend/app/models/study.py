"""Study models for medical imaging data."""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import (
    Column, Integer, String, Boolean, Text, ForeignKey, DateTime, func,
    JSON
)
from sqlalchemy.orm import relationship
from app.models.base import Base


class Study(Base):
    """
    Medical study model.
    Represents a patient study with multiple series.
    """
    __tablename__ = 'studies'

    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(100), nullable=False, index=True)
    patient_name = Column(String(255), nullable=True)
    study_instance_uid = Column(String(500), unique=True, nullable=False, index=True)
    series_instance_uid = Column(String(500), nullable=True)
    modality = Column(String(50), nullable=False, default="MR")  # MR, CT, PET, etc.
    acquisition_date = Column(DateTime, nullable=True)
    study_date = Column(DateTime, nullable=True)
    referring_physician = Column(String(255), nullable=True)
    institution_name = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="completed", nullable=False)  # completed, cancelled
    created_by = Column(Integer, ForeignKey('users.id'), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    series = relationship("StudySeries", back_populates="study")
    images = relationship("StudyImage", back_populates="series")
    jobs = relationship("ProcessingJob", back_populates="study", cascade="all, delete-orphan")
    created_by_user = relationship("User", back_populates="studies", foreign_keys=[created_by])

    def __repr__(self) -> str:
        return f"<Study(id={self.id}, patient_id='{self.patient_id}')>"


class StudySeries(Base):
    """
    Study series model.
    Groups images within a study.
    """
    __tablename__ = 'study_series'

    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(Integer, ForeignKey('studies.id'), nullable=False)
    series_number = Column(Integer, nullable=False)
    modality = Column(String(50), nullable=False)
    protocol_name = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    instance_uid = Column(String(500), unique=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    study = relationship("Study", back_populates="series")
    images = relationship("StudyImage", back_populates="series")

    def __repr__(self) -> str:
        return f"<StudySeries(id={self.id}, study_id={self.study_id})>"


class StudyImage(Base):
    """
    Individual image within a series.
    """
    __tablename__ = 'study_images'

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_id = Column(Integer, ForeignKey('study_series.id'), nullable=False)
    image_index = Column(Integer, nullable=False)
    sop_instance_uid = Column(String(500), unique=True, nullable=False)
    media_type = Column(String(50), nullable=True)  # JPEG, PNG, NIfTI, etc.
    file_path = Column(String(1000), nullable=True)
    file_size = Column(Integer, nullable=True)  # in bytes
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    series = relationship("StudySeries", back_populates="images")

    def __repr__(self) -> str:
        return f"<StudyImage(id={self.id}, series_id={self.series_id})>"
