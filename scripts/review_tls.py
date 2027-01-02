"""Issue a short-lived private IP certificate in an existing access-controlled folder."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from ml.review_web import bind_address


def issue(host):
    host = bind_address(host)
    base = Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI-Backups"
    if not base.is_dir() or base.resolve() != base:
        raise ValueError("Protected local folder required")
    dest = Path(tempfile.mkdtemp(prefix="phone-tls-", dir=base))
    exe = Path(os.environ["ProgramFiles"]) / "Git/usr/bin/openssl.exe"

    def invoke(*args):
        subprocess.run([exe, *args], cwd=dest, check=True)

    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        key = Path(tmp) / "issuer.key"
        common = ["req", "-new", "-newkey", "rsa:3072", "-noenc", "-quiet", "-sha256"]
        invoke(
            *common,
            "-x509",
            "-days",
            "3",
            "-subj",
            "/CN=CivicSense Temporary Review CA",
            "-addext",
            "basicConstraints=critical,CA:TRUE,pathlen:0",
            "-addext",
            "keyUsage=critical,keyCertSign,cRLSign",
            "-keyout",
            key,
            "-out",
            "issuer.pem",
        )
        invoke(
            *common,
            "-subj",
            "/CN=" + host,
            "-keyout",
            "server.key",
            "-out",
            "server.csr",
        )
        (dest / "extensions.cnf").write_text(
            f"subjectAltName=IP:{host}\nbasicConstraints=critical,CA:FALSE\n"
            "extendedKeyUsage=serverAuth\nkeyUsage=critical,digitalSignature,keyEncipherment\n"
        )
        invoke(
            "x509",
            "-req",
            "-in",
            "server.csr",
            "-CA",
            "issuer.pem",
            "-CAkey",
            key,
            "-days",
            "2",
            "-sha256",
            "-extfile",
            "extensions.cnf",
            "-out",
            "server.pem",
        )
    invoke(
        "verify",
        "-CAfile",
        "issuer.pem",
        "-verify_ip",
        host,
        "-purpose",
        "sslserver",
        "server.pem",
    )
    invoke(
        "x509", "-in", "issuer.pem", "-outform", "DER", "-out", "CivicSense-Review.crt"
    )
    invoke("x509", "-in", "issuer.pem", "-noout", "-fingerprint", "-sha256")
    invoke("x509", "-in", "server.pem", "-noout", "-enddate")
    print(dest)


if __name__ == "__main__":
    issue(sys.argv[1])
