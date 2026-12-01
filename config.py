import os
from urllib.parse import urlparse

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

TENANT_ID     = os.environ["TENANT_ID"]
CLIENT_ID     = os.environ["CLIENT_ID"]
CLIENT_SECRET = os.environ["CLIENT_SECRET"]

FLASK_SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "change-this-in-env")

AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"

ENVIRONMENTS = {
    "DHF":        os.environ.get("DHF_URL",        "").rstrip("/"),
    "CONFINANCE": os.environ.get("CONFINANCE_URL", "").rstrip("/"),
}

STOCK_MARKET_SHEET_URL = os.environ.get("STOCK_MARKET_SHEET_URL", "")

ACCOUNT_BALANCE_SHEET_ID = os.environ.get("ACCOUNT_BALANCE_SHEET_ID", "")

RATES_SHEET_ID = os.environ.get("RATES_SHEET_ID", "")

AVAILABILITY_SHEET_ID = os.environ.get("AVAILABILITY_SHEET_ID", "")

LOG_DIR = os.environ.get("LOG_DIR", "")

HISTORIC_BOLSA_SHEET_ID = os.environ.get("HISTORIC_BOLSA_SHEET_ID", "")

GUARANTEES_SHEET_ID = os.environ.get("GUARANTEES_SHEET_ID", "")

COMPANY_SUBACCOUNT_SHEET = {
    "DHF":        os.environ.get("COMPANY_SUBACCOUNT_SHEET_DHF", ""),
    "CONFINANCE": os.environ.get("COMPANY_SUBACCOUNT_SHEET_CONFINANCE", ""),
}

def scope_for(url: str) -> str:
    return f"{url}/user_impersonation"

def server_for(url: str) -> str:
    return urlparse(url).hostname

def database_for(url: str) -> str:
    return urlparse(url).hostname.split(".")[0]

LOGIN_SCOPES = [scope_for(next(iter(ENVIRONMENTS.values())))]