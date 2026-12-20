"""Gotham National Bank - Payments API."""
import logging

from flask import Flask, jsonify

from gnb import config
from gnb.db import close_db, init_db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(config)
    if test_config:
        app.config.update(test_config)

    logging.basicConfig(level=logging.DEBUG)

    from gnb.routes import accounts, admin, auth, cards, kyc, loans, notifications, payments, reports, statements, transfers

    app.register_blueprint(accounts.bp)
    app.register_blueprint(transfers.bp)
    app.register_blueprint(payments.bp)
    app.register_blueprint(statements.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(kyc.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(reports.bp)
    app.register_blueprint(loans.bp)
    app.register_blueprint(cards.bp)
    app.register_blueprint(notifications.bp)

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    @app.get("/health")
    def health():
        return jsonify(status="ok", service="gnb-payments-api")

    return app
