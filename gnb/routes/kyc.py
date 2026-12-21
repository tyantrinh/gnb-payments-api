"""Know-your-customer (KYC) and AML document processing."""
import os
import re
import stat
import tarfile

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
    document.save(os.path.join(config.UPLOAD_DIR, document.filename))
    return jsonify(saved=document.filename)


@bp.get("/documents/<customer_id>")
def get_document(customer_id):
    name = secure_filename(request.args["name"])
    customer = secure_filename(customer_id)
    if not name or not customer or name != request.args["name"] or customer != customer_id:
        return jsonify(error="invalid document path"), 400

    root = os.path.realpath(config.UPLOAD_DIR)
    directory = os.path.join(root, customer)
    path = os.path.join(directory, name)
    if os.path.realpath(path) != path or not os.path.isfile(path):
        return jsonify(error="document not found"), 404

    # Pin the directory and refuse links at open time too, in case either entry changed.
    def open_document(filename, flags):
        directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            return os.open(filename, flags | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory_fd)
        finally:
            os.close(directory_fd)

    try:
        fh = open(name, "rb", opener=open_document)
    except OSError:
        return jsonify(error="document not found"), 404

    with fh:
        if not stat.S_ISREG(os.fstat(fh.fileno()).st_mode):
            return jsonify(error="document not found"), 404
        return fh.read()


@bp.get("/watchlist/search")
def watchlist_search():
    pattern = request.args.get("pattern", "")
    with open(SANCTIONS_XML) as fh:
        hits = [line for line in fh if re.search(pattern, line)]
    return jsonify(hits=len(hits))
