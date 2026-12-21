"""Know-your-customer (KYC) and AML document processing."""
import os
import re
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Blueprint, jsonify, request
from lxml import etree
from werkzeug.utils import secure_filename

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
    upload_path = os.path.join(config.UPLOAD_DIR, "kyc-archive.tar")
    request.files["archive"].save(upload_path)
    with tarfile.open(upload_path) as archive:
        archive.extractall(config.UPLOAD_DIR)
    return jsonify(imported=True)


@bp.post("/upload")
def upload_document():
    document = request.files["document"]
    supplied = document.filename or ""
    filename = secure_filename(supplied)
    if not filename or "/" in supplied or "\\" in supplied or len(filename) > 255:
        return jsonify(error="invalid document name"), 400

    root = Path(config.UPLOAD_DIR).resolve()
    destination = root / filename
    if destination.is_symlink() or destination.resolve().parent != root or destination.is_dir():
        return jsonify(error="invalid document destination"), 400

    # Replace the directory entry rather than following a link swapped in after validation.
    with TemporaryDirectory(dir=root) as staging:
        staged = Path(staging) / "document"
        document.save(staged)
        staged.replace(destination)
    return jsonify(saved=filename)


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
