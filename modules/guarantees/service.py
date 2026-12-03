from config import GUARANTEES_SHEET_ID
from sources.gsheet import read_tab_grid
from modules.portfolio.service import build_portfolio
from domain.guarantees import (build_guarantee_rows, clients_without_file, company_names, expired_count,
                               guarantees_count, portfolio_by_client, put_portfolio_amounts)

GUARANTEES_GID = "13134363"
GUARANTEES_RANGE = "A1:AH"


def build_guarantees():
    if not GUARANTEES_SHEET_ID:
        return {}
    grid = read_tab_grid(GUARANTEES_SHEET_ID, GUARANTEES_GID, GUARANTEES_RANGE)
    rows = build_guarantee_rows(grid)
    totals = portfolio_by_client(build_portfolio())
    put_portfolio_amounts(rows, totals)
    return {
        "rows": rows,
        "count": guarantees_count(rows),
        "expired": expired_count(rows),
        "without_file": clients_without_file(company_names(grid), totals),
    }
