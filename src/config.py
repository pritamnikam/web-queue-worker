"""Configuration for web-queue-worker."""
import os
from typing import Optional


class Settings:
    """Application settings from environment variables."""
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://webuser:webpass@localhost:5432/webqueuedb"
    )
    
    # Artemis/STOMP
    ARTEMIS_HOST: str = os.getenv("ARTEMIS_HOST", "localhost")
    ARTEMIS_PORT: int = int(os.getenv("ARTEMIS_PORT", "61616"))
    ARTEMIS_USER: str = os.getenv("ARTEMIS_USER", "artemisuser")
    ARTEMIS_PASSWORD: str = os.getenv("ARTEMIS_PASSWORD", "artemispass")
    
    # Application
    APP_NAME: str = "Web Queue Worker"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Workers
    WORKER_THREADS: int = int(os.getenv("WORKER_THREADS", "4"))
    OUTBOX_RELAY_INTERVAL: int = int(os.getenv("OUTBOX_RELAY_INTERVAL", "5"))  # seconds
    OUTBOX_BATCH_SIZE: int = int(os.getenv("OUTBOX_BATCH_SIZE", "100"))


settings = Settings()
