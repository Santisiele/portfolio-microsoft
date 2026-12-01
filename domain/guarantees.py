from domain.balances import parse_amount

COMPANY_COLUMN = "Empresa"
GUARANTEE_COLUMN = "Fianza"
AMOUNT_COLUMN = "Monto"
ORDER_KEY = "fianza_orden"
COMPANY_INDEX = 0
GUARANTEE_INDEX = 20
AMOUNT_INDEX = 33
CENTURY = "20"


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


def build_guarantee_rows(grid):
    rows = []
    for line in grid[1:]:
        company = _at(line, COMPANY_INDEX)
        if not company:
            continue
        guarantee = _at(line, GUARANTEE_INDEX)
        rows.append({
            COMPANY_COLUMN: company,
            GUARANTEE_COLUMN: guarantee_date(guarantee),
            ORDER_KEY: iso_date(guarantee),
            AMOUNT_COLUMN: parse_amount(_at(line, AMOUNT_INDEX)),
        })
    return rows


def guarantees_count(rows):
    return sum(1 for row in rows if row[GUARANTEE_COLUMN])
