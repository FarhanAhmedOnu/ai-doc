from pathlib import Path
from huey import SqliteHuey
from app.config import get_settings

settings = get_settings()
db_path = Path(settings.data_dir) / "huey.db"

# Ensure the ./var folder exists before Huey tries to write the db file
db_path.parent.mkdir(parents=True, exist_ok=True)

# SqliteHuey is a durable, multi-process queue backed by SQLite
huey = SqliteHuey("docintel-queue", filename=str(db_path))