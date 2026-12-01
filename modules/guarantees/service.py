from config import GUARANTEES_SHEET_ID
from sources.gsheet import read_tab_grid
from domain.guarantees import build_guarantee_rows, expired_count, guarantees_count

GUARANTEES_GID = "13134363"
GUARANTEES_RANGE = "A1:AH"


def build_guarantees():
    if not GUARANTEES_SHEET_ID:
        return {}
    rows = build_guarantee_rows(read_tab_grid(GUARANTEES_SHEET_ID, GUARANTEES_GID, GUARANTEES_RANGE))
    return {
        "rows": rows,
        "count": guarantees_count(rows),
        "expired": expired_count(rows),
    }
