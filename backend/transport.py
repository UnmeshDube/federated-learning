"""Local demo PKI. Distinct issuing authorities for server and client roles."""
import datetime
import ipaddress
import json
import ssl
import threading

import httpx
import uvicorn
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

PEM = serialization.Encoding.PEM


def issue(name, authority=None):
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])
    now = datetime.datetime.now(datetime.UTC)
    cert = (x509.CertificateBuilder().subject_name(subject)
            .issuer_name(authority[0].subject if authority else subject)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(minutes=5))
            .not_valid_after(now + datetime.timedelta(days=30))
            .add_extension(x509.BasicConstraints(ca=authority is None, path_length=None), True))
    cert = cert.add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
    cert = cert.add_extension(x509.KeyUsage(
        digital_signature=True, content_commitment=False, key_encipherment=False,
        data_encipherment=False, key_agreement=False, key_cert_sign=authority is None,
        crl_sign=authority is None, encipher_only=False, decipher_only=False), True)
    if authority:
        cert = cert.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(
            authority[1].public_key()), False)
        san = x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address("127.0.0.1"))])
        cert = cert.add_extension(san, False)
    return cert.sign(authority[1] if authority else key, hashes.SHA256()), key


def provision(root, sites=range(1, 6)):
    for i in sites:
        directory = root / "tls" / str(i)
        directory.mkdir(exist_ok=True, parents=True)
        for name in ("hospital", "office"):
            ca = issue(f"{name}-{i}-issuer")
            cert, key = issue(f"{name}-{i}", ca)
            (directory / (name + ".crt")).write_bytes(ca[0].public_bytes(PEM))
            (directory / (name + ".pem")).write_bytes(cert.public_bytes(PEM))
            (directory / (name + ".key")).write_bytes(key.private_bytes(
                PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))


def serve(app, directory, port):
    threading.Thread(target=uvicorn.run, args=(app,), kwargs={
        "host": "127.0.0.1", "port": port, "access_log": False,
        "ssl_certfile": str(directory / "hospital.pem"),
        "ssl_keyfile": str(directory / "hospital.key"),
        "ssl_ca_certs": str(directory / "office.crt"),
        "ssl_cert_reqs": ssl.CERT_REQUIRED}, daemon=True).start()


def send(root, site, payload):
    directory = root / "tls" / str(site)
    ctx = ssl.create_default_context(cafile=str(directory / "hospital.crt"))
    ctx.load_cert_chain(directory / "office.pem", directory / "office.key")
    plan = payload.get("plan", {})
    timeout = 15.
    if payload["action"] == "train":
        timeout = plan.get("timeout", 15.)
        if plan.get("fault") == "Timeout" and plan.get("target") == site:
            timeout = .25
    with httpx.Client(verify=ctx, trust_env=False, timeout=timeout) as client:
        url = f"https://127.0.0.1:{9310 + site}/work"
        with client.stream("POST", url, json=payload) as response:
            response.raise_for_status()
            data = bytearray()
            for chunk in response.iter_raw():
                if len(data) + len(chunk) > 8192:
                    raise ValueError("excessive reply")
                data.extend(chunk)
            return json.loads(data), len(response.request.content), len(data)
