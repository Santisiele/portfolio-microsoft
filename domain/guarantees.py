from datetime import date
from decimal import Decimal

from domain.balances import parse_amount
from domain.names import normalize_name

COMPANY_COLUMN = "Empresa"
GUARANTEE_COLUMN = "Fianza"
AMOUNT_COLUMN = "Monto"
PORTFOLIO_COLUMN = "Cartera"
CLIENT_COLUMN = "Cliente"
PORTFOLIO_AMOUNT_COLUMN = "Importe"
DIFFERENCE_COLUMN = "Diferencia"
LEVEL_KEY = "nivel"
LEVEL_OVER = "rojo"
LEVEL_CLOSE = "amarillo"
LEVEL_OK = "verde"
CLOSE_RATIO = 0.8
ORDER_KEY = "fianza_orden"
EXPIRED_KEY = "vencida"
COMPANY_INDEX = 0
KIND_INDEX = 1
GUARANTEE_INDEX = 20
AMOUNT_INDEX = 33
CENTURY = "20"
SKIPPED_KIND = "UNIPERSONAL"
NO_GUARANTEE_LABEL = "Sin fianza"
HAS_GUARANTEE_KEY = "tiene_fianza"


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def _at(line, index):
    return _text(line[index]) if index < len(line) else ""


def has_guarantee(value):
    return bool(_text(value))


def iso_date(value):
    parts = _text(value).split("/")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        return ""
    day, month, year = parts
    if len(year) == 2:
        year = CENTURY + year
    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"


def guarantee_date(value):
    iso = iso_date(value)
    if not iso:
        return _text(value)
    year, month, day = iso.split("-")
    return f"{day}/{month}/{year}"


def is_skipped_kind(value):
    return _text(value).upper() == SKIPPED_KIND


def is_expired(iso, today=None):
    return bool(iso) and iso < (today or date.today()).isoformat()


def build_guarantee_rows(grid, today=None):
    today = today or date.today()
    rows = []
    for line in grid[1:]:
        company = _at(line, COMPANY_INDEX)
        if not company or is_skipped_kind(_at(line, KIND_INDEX)):
            continue
        guarantee = _at(line, GUARANTEE_INDEX)
        iso = iso_date(guarantee)
        rows.append({
            COMPANY_COLUMN: company,
            GUARANTEE_COLUMN: guarantee_date(guarantee) or NO_GUARANTEE_LABEL,
            HAS_GUARANTEE_KEY: has_guarantee(guarantee),
            ORDER_KEY: iso,
            EXPIRED_KEY: is_expired(iso, today),
            AMOUNT_COLUMN: parse_amount(_at(line, AMOUNT_INDEX)),
        })
    return rows


def company_names(grid):
    names = [_at(line, COMPANY_INDEX) for line in grid[1:]]
    return [name for name in names if name]


def guarantees_count(rows):
    return sum(1 for row in rows if row[HAS_GUARANTEE_KEY])


def expired_count(rows):
    return sum(1 for row in rows if row[EXPIRED_KEY])


def _amount(value):
    if isinstance(value, (int, float, Decimal)):
        return float(value)
    return parse_amount(value) or 0.0


def portfolio_by_client(rows):
    totals = {}
    for row in rows:
        name = _text(row.get(CLIENT_COLUMN))
        key = normalize_name(name)
        if not key:
            continue
        client = totals.setdefault(key, {CLIENT_COLUMN: name, "total": 0.0})
        client["total"] += _amount(row.get(PORTFOLIO_AMOUNT_COLUMN))
    return totals


def usage_level(has_file_guarantee, amount, portfolio):
    if not has_file_guarantee:
        return LEVEL_OVER
    if not amount or portfolio is None:
        return ""
    ratio = portfolio / amount
    if ratio > 1:
        return LEVEL_OVER
    if ratio >= CLOSE_RATIO:
        return LEVEL_CLOSE
    return LEVEL_OK


def difference(amount, portfolio):
    if amount is None:
        return None
    return amount - (portfolio or 0)


def put_portfolio_amounts(rows, totals):
    for row in rows:
        client = totals.get(normalize_name(row[COMPANY_COLUMN]))
        row[PORTFOLIO_COLUMN] = client["total"] if client else None
        row[LEVEL_KEY] = usage_level(row[HAS_GUARANTEE_KEY], row[AMOUNT_COLUMN], row[PORTFOLIO_COLUMN])
        row[DIFFERENCE_COLUMN] = difference(row[AMOUNT_COLUMN], row[PORTFOLIO_COLUMN])
    return rows


def clients_without_file(names, totals):
    known = {normalize_name(name) for name in names}
    missing = [client for key, client in totals.items() if key not in known]
    return sorted(missing, key=lambda client: -client["total"])
