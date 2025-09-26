import os
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, DECIMAL, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine

Base = declarative_base()

class Client(Base):
    __tablename__ = 'clients'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    birth_date = Column(DateTime, nullable=False)
    region = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship with accounts
    accounts = relationship("Account", back_populates="client")

class Account(Base):
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey('clients.id'), nullable=False)
    balance = Column(DECIMAL(15, 2), nullable=False, default=0.00)
    open_date = Column(DateTime, nullable=False)
    account_type = Column(String(50), default='checking')  # checking, savings, credit
    
    # Relationships
    client = relationship("Client", back_populates="accounts")
    transactions = relationship("Transaction", back_populates="account")

class Transaction(Base):
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)
    amount = Column(DECIMAL(15, 2), nullable=False)
    date = Column(DateTime, nullable=False)
    type = Column(String(50), nullable=False)  # deposit, withdrawal, transfer, payment
    description = Column(Text)
    
    # Relationship
    account = relationship("Account", back_populates="transactions")

# Database connection utility
def get_database_engine():
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        raise ValueError("DATABASE_URL environment variable is required")
    
    engine = create_engine(
        database_url,
        pool_recycle=300,
        pool_pre_ping=True,
        echo=False  # Set to True for SQL debugging
    )
    return engine

def create_tables():
    """Create all tables in the database"""
    engine = get_database_engine()
    Base.metadata.create_all(engine)
    return engine

def get_session():
    """Get a database session"""
    engine = get_database_engine()
    Session = sessionmaker(bind=engine)
    return Session()