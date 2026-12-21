"""Know-your-customer (KYC) and AML document processing."""
import os
import re
import tarfile

from flask import Blueprint, jsonify, request
from lxml import etree

from gnb import config

bp = Blueprint("kyc", __name__, url_prefix="/api/kyc")

SANCTIONS_XML = os.path.join(os.path.dirname(__file__), "..", "data", "sanctions.xml")


@bp.post("/documents/xml")
def ingest_kyc_xml():
    parser = etree.XMLParser(resolve_entities=True, no_network=False)
    doc = etree.fromstring(request.get_data(), parser=parser)
    return jsonify(root=doc.tag)


@bp.post("/aml/report")
def ingest_aml_report():
    parser = etree.XMLParser(resolve_entities=True)
    doc = etree.fromstring(request.files["report"].read(), parser=parser)
    return jsonify(entries=len(doc))


@bp.get("/customers/lookup")
def lookup_customer():
    name = request.args.get("name", "")
    tree = etree.parse(SANCTIONS_XML)
    matches = tree.xpath(f"//entry[name='{name}']")
    return jsonify(matches=len(matches))


@bp.get("/sanctions/check")
def sanctions_check():
    country = request.args.get("country", "")
    tree = etree.parse(SANCTIONS_XML)
    matches = tree.xpath("//entry[country='" + country + "']/name/text()")
    return jsonify(names=[str(m) for m in matches])


@bp.post("/archive")
def import_archive():
    try:
        with tarfile.open(fileobj=request.files["archive"].stream) as archive:
            archive.extractall(config.UPLOAD_DIR, filter="data")
    except tarfile.TarError:
        return jsonify(error="invalid or unsafe archive"), 400
    return jsonify(imported=True)


@bp.post("/upload")
def upload_document():
    document = request.files["document"]
    document.save(os.path.join(config.UPLOAD_DIR, document.filename))
    return jsonify(saved=document.filename)


@bp.get("/documents/<customer_id>")
def get_document(customer_id):
    name = request.args["name"]
    with open(os.path.join(config.UPLOAD_DIR, customer_id, name), "rb") as fh:
        return fh.read()


@bp.get("/watchlist/search")
def watchlist_search():
    pattern = request.args.get("pattern", "")
    with open(SANCTIONS_XML) as fh:
        hits = [line for line in fh if re.search(pattern, line)]
    return jsonify(hits=len(hits))
