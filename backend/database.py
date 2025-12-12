from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, Float, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from config import settings

# Database engine and session - UOIONHHC
engine = create_engine(
    settings.database_url, 
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Template(Base):
    """Template model for storing document templates"""
    __tablename__ = "templates"
    
    id = Column(Integer, primary_key=True, index=True)
    template_id = Column(String, unique=True, index=True)
    title = Column(String, index=True)
    file_description = Column(Text)
    doc_type = Column(String, index=True)
    jurisdiction = Column(String)
    similarity_tags = Column(JSON)  # List of tags
    body_md = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    variables = relationship("TemplateVariable", back_populates="template", cascade="all, delete-orphan")
    instances = relationship("Instance", back_populates="template")


class TemplateVariable(Base):
    """Template variable model"""
    __tablename__ = "template_variables"
    
    id = Column(Integer, primary_key=True, index=True)
    template_id = Column(Integer, ForeignKey("templates.id"))
    key = Column(String)
    label = Column(String)
    description = Column(Text)
    example = Column(String)
    required = Column(Boolean, default=False)
    dtype = Column(String, default="string")
    regex = Column(String, nullable=True)
    enum = Column(JSON, nullable=True)
    
    template = relationship("Template", back_populates="variables")


class Document(Base):
    """Document model for uploaded files"""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    mime = Column(String)
    raw_text = Column(Text)
    embedding = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Instance(Base):
    """Instance model for draft generation history"""
    __tablename__ = "instances"
    
    id = Column(Integer, primary_key=True, index=True)
    template_id = Column(Integer, ForeignKey("templates.id"))
    user_query = Column(Text)
    answers_json = Column(JSON)
    draft_md = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    template = relationship("Template", back_populates="instances")


def get_db():
    """Dependency for database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
