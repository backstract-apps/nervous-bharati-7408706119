

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-2eaaee2f69c74a35aee6d272d79b4cd4-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE1MDAwMjksInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjOWFkLTFlMDEtNzIxZi1hNjkyLTczZGMzYTYzMTM2MiJdfSwicnciOnsibnMiOlsiMDE5ZWM5YWQtMWUwMS03MjFmLWE2OTItNzNkYzNhNjMxMzYyIl19fSwicmlkIjoiMDE0M2IxMzQtMTBiZC00YjNmLTk1MGQtZjEwZTQ5OTQ2OGRjIn0.olRwODDvUEwpdgS9JPWDny8c98KzURec66lxa1GLs4L1GKPsnSAIm9I7GwIqOF5kDg8JvDgX0C6r_c6CNZHvAQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

