from __future__ import annotations

import secrets
from datetime import datetime
from pathlib import Path
from typing import Tuple

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography import x509
from cryptography.x509.oid import NameOID


class CertificateService:
    """Service for managing certificates and keys."""
    
    def __init__(self, keys_dir: Path):
        self.keys_dir = keys_dir
        self.key_path = keys_dir / "dev_key.pem"
        self.cert_path = keys_dir / "dev_cert.pem"
    
    def ensure_dev_cert(self) -> Tuple[Path, Path]:
        """Ensure development certificate exists, create if needed."""
        if self.key_path.exists() and self.cert_path.exists():
            return self.key_path, self.cert_path
        
        self.keys_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate RSA private key
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "CA"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "Local"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Dev Cert"),
            x509.NameAttribute(NameOID.COMMON_NAME, "dev@example.com"),
        ])
        
        cert = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(issuer)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.utcnow())
            .not_valid_after(datetime.utcnow().replace(year=datetime.utcnow().year + 3))
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .sign(private_key=key, algorithm=None)
        )
        
        # Write key
        key_bytes = key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
        self.key_path.write_bytes(key_bytes)
        
        # Write cert
        cert_bytes = cert.public_bytes(serialization.Encoding.PEM)
        self.cert_path.write_bytes(cert_bytes)
        
        return self.key_path, self.cert_path