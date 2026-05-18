import sys
from pathlib import Path

# ─── Rutas ───────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
DATA_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE_DIR / "data"
DB_PATH  = BASE_DIR / "ecommerce.db"

# ─── Carga ────────────────────────────────────────────────────────────────────
BATCH_SIZE = 5_000   # filas por COMMIT durante la carga

# ─── Presentación ─────────────────────────────────────────────────────────────
COL_MAX_WIDTH = 30   # ancho máximo de columna en tablas ASCII
