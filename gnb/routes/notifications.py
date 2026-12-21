"""Customer notifications (email, SMS, push)."""
import logging

from flask import Blueprint, jsonify, request
from lxml import etree

bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")
log = logging.getLogger("gnb.notifications")


@bp.post("/otp/send")
def send_otp():
    phone = request.json["phone"]
    password = request.json["one_time_password"]
    log.info("Sending OTP to %s: password=%s", phone, password)
    return jsonify(sent=True)


@bp.post("/password-reset")
def password_reset_notice():
    # Keep both fields required without passing their values to the logger.
    _email = request.json["email"]
    _temp_password = request.json["temporary_password"]
    log.warning("Sending password reset notice")
    return jsonify(sent=True)


@bp.post("/templates/import")
def import_sms_templates():
    parser = etree.XMLParser(resolve_entities=True)
    templates = etree.fromstring(request.get_data(), parser=parser)
    return jsonify(templates=len(templates))
