from datetime import datetime
from sqlalchemy import (
    Column, Integer, BigInteger, String, Float, Boolean, Text, JSON, DateTime, ForeignKey,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Age(Base):
    __tablename__ = "ages"

    id = Column(Integer, primary_key=True)
    code = Column(String(10), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    intro_text = Column(Text)

    blocks = relationship("Block", back_populates="age", order_by="Block.order_num")


class Block(Base):
    __tablename__ = "blocks"

    id = Column(Integer, primary_key=True)
    age_id = Column(Integer, ForeignKey("ages.id"), nullable=False)
    code = Column(String(30), nullable=False)
    name = Column(String(100))
    order_num = Column(Integer, nullable=False)

    age = relationship("Age", back_populates="blocks")
    questions = relationship("Question", back_populates="block", order_by="Question.order_num")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True)
    block_id = Column(Integer, ForeignKey("blocks.id"), nullable=False)
    order_num = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    question_type = Column(String(20), default="choice")

    block = relationship("Block", back_populates="questions")
    options = relationship("Option", back_populates="question", order_by="Option.score.desc()")


class Option(Base):
    __tablename__ = "options"

    id = Column(Integer, primary_key=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    text = Column(String(255), nullable=False)
    score = Column(Float, nullable=False)

    question = relationship("Question", back_populates="options")


class CompletedResult(Base):
    __tablename__ = "completed_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, index=True)
    username = Column(String(100), nullable=True)
    first_name = Column(String(100))
    last_name = Column(String(100), nullable=True)
    age_code = Column(String(10), nullable=False)
    result_level = Column(String(20), nullable=True)
    life_model = Column(String(30), nullable=True)
    average_score = Column(Float, nullable=False)
    scores = Column(JSON, nullable=False)
    speech_level = Column(Integer, nullable=True)
    weak_blocks = Column(JSON, nullable=True)
    uneven_profile = Column(Boolean, default=False)
    critical_block_flag = Column(Boolean, default=False)
    result_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Admin(Base):
    __tablename__ = "admins"

    user_id = Column(BigInteger, primary_key=True)
    username = Column(String(100), nullable=True)
    first_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class TextTemplate(Base):
    __tablename__ = "text_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    age_id = Column(Integer, ForeignKey("ages.id"), nullable=True)
    template_key = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)

    age = relationship("Age")


class CTAButton(Base):
    __tablename__ = "cta_buttons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    block_code = Column(String(50), nullable=False)
    level = Column(String(20), nullable=True)
    label = Column(String(100), nullable=False)
    url = Column(String(255), nullable=True)
    callback_data = Column(String(100), nullable=True)
    priority = Column(Integer, default=0)
