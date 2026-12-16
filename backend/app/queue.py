from pathlib import Path
from huey import SqliteHuey
from app.config import get_settings

settings = get_settings()
db_path = Path(settings.data_dir) / "huey.db"

# SqliteHuey is a durable, multi-process queue backed by SQLite
huey = SqliteHuey("docintel-queue", filename=str(db_path))