import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
TESTS = ROOT / "tests"

# src comes first, so the scenarios exercise the application modules. tests is
# kept at the end as a fallback for modules that are not in src yet
# (queue_display), the same way the unit tests resolve their imports.
sys.path.insert(0, str(SRC))
if str(TESTS) not in sys.path:
    sys.path.append(str(TESTS))

import database  # noqa: E402


def before_scenario(context, scenario):
    """Give every scenario its own empty database."""
    tmp = tempfile.TemporaryDirectory()
    context.tmpdir = tmp
    context.original_db_path = database.DATABASE_PATH
    database.DATABASE_PATH = Path(tmp.name) / "scenario.db"
    with redirect_stdout(io.StringIO()):
        database.initialize_database()


def after_scenario(context, scenario):
    database.DATABASE_PATH = context.original_db_path
    context.tmpdir.cleanup()
