from __future__ import annotations

import io
import secrets
from pathlib import Path
from typing import Tuple

from cryptography.hazmat.primitives import serialization
from pyhanko.sign import signers
from pyhanko.sign.general import load_cert_from_pemder
from pyhanko.sign.validation import validate_pdf_signature
from pyhanko_certvalidator import ValidationContext

from services.certificate_service import CertificateService


class PDFService:
    """Service for PDF operations like signing and validation."""
    
    def __init__(self, keys_dir: Path = None):
        if keys_dir is None:
            from pathlib import Path as PathLib
            keys_dir = PathLib(__file__).resolve().parent.parent / "keys"
        self.cert_service = CertificateService(keys_dir)
    
    def sign_pdf(self, input_path: Path, output_dir: Path) -> Tuple[Path, bool]:
        """Sign PDF and return path to signed file and validation status."""
        key_path, cert_path = self.cert_service.ensure_dev_cert()
        
        # Load key and certificate for pyHanko signer
        with key_path.open("rb") as f:
            key = serialization.load_pem_private_key(f.read(), password=None)
        with cert_path.open("rb") as f:
            cert = load_cert_from_pemder(f.read())
        
        signer = signers.SimpleSigner(
            signing_key=key,
            cert=cert,
            other_certs=[],
            prefer_pss=False,
        )
        
        with input_path.open("rb") as inf:
            pdf_bytes = inf.read()
        
        meta = signers.PdfSignatureMetadata(field_name=None, reason="Demo signature")
        out = io.BytesIO()
        signers.sign_pdf(io.BytesIO(pdf_bytes), signature_meta=meta, signer=signer, output=out)
        
        signed_name = f"signed_{secrets.token_hex(4)}_{input_path.name}"
        signed_path = output_dir / signed_name
        signed_path.write_bytes(out.getvalue())
        
        # Quick validation
        vc = ValidationContext(allow_fetching=False)
        status = validate_pdf_signature(str(signed_path), -1, validation_context=vc)
        valid = bool(status.trusted)
        
        return signed_path, valid