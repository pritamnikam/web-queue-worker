"""Web Queue Worker - Entry point."""
import uvicorn

from src.main import app  # noqa: F401


def main():
    """Run the application."""
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )


if __name__ == "__main__":
    main()
