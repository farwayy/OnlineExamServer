"""Runtime configuration for the Online Exam TCP Server."""
from dataclasses import dataclass
import os
@dataclass(frozen=True)
class Config:
    host: str = os.getenv("EXAM_HOST", "127.0.0.1")
    port: int = int(os.getenv("EXAM_PORT", "8765"))
    db_path: str = os.getenv("EXAM_DB", "exam.sqlite3")
    backlog: int = int(os.getenv("EXAM_BACKLOG", "512"))
    max_connections: int = int(os.getenv("EXAM_MAX_CONNECTIONS", "2500"))
    max_frame: int = int(os.getenv("EXAM_MAX_FRAME", str(1024*1024)))
    read_timeout: float = float(os.getenv("EXAM_READ_TIMEOUT", "45"))
    exam_seconds: int = int(os.getenv("EXAM_SECONDS", "3600"))
    heartbeat_seconds: int = int(os.getenv("EXAM_HEARTBEAT", "30"))
