"""Application configuration for the GNB Payments API."""
import os

DATABASE = os.environ.get("GNB_DATABASE", os.path.join(os.path.dirname(__file__), "..", "gnb.sqlite3"))
STATEMENTS_DIR = os.environ.get("GNB_STATEMENTS_DIR", "/var/gnb/statements")
UPLOAD_DIR = os.environ.get("GNB_UPLOAD_DIR", "/var/gnb/uploads")
REPORTS_DIR = os.environ.get("GNB_REPORTS_DIR", "/var/gnb/reports")
LOG_DIR = os.environ.get("GNB_LOG_DIR", "/var/log/gnb")

SECRET_KEY = "gnb-flask-session-key-2019"
JWT_SECRET = "gotham-jwt-signing-key"
CORE_BANKING_USER = "svc_payments"
CORE_BANKING_PASSWORD = "Wayne$Vault2019!"
CARD_NETWORK_URL = "https://cardnet.gnb-partners.example/authorize"
FX_RATES_URL = "https://fx.gnb-partners.example/rates"
ALLOWED_CALLBACK_DOMAIN = "gothamnationalbank.example"
STATEMENT_SOURCE_HOSTS = (ALLOWED_CALLBACK_DOMAIN,)
DEBUG = True
