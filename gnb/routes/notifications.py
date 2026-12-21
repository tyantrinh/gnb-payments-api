"""Customer notifications (email, SMS, push)."""
import logging

from flask import Blueprint, jsonify, request
from lxml import etree

bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")
log = logging.getLogger("gnb.notifications")


@bp.post("/otp/send")
def send_otp():
    # Keep both fields required without passing their values to the logger.
    _phone = request.json["phone"]
    _password = request.json["one_time_password"]
    log.info("Sending OTP")
    return jsonify(sent=True)


@bp.post("/password-reset")
def password_reset_notice():
    email = request.json["email"]
    temp_password = request.json["temporary_password"]
    log.warning("Temporary password for %s is %s", email, temp_password)
    return jsonify(sent=True)


@bp.post("/templates/import")
def import_sms_templates():
    parser = etree.XMLParser(resolve_entities=True)
    templates = etree.fromstring(request.get_data(), parser=parser)
    return jsonify(templates=len(templates))
