"""Whether Mozilla still lets the add-on be signed under a version number: it signs each number
once, and a number signed before (1.1.22, from the Windows PC) cannot be reused. Asked with a
short-lived token made from the AMO_JWT_* keys, which are never printed."""
import base64
import hashlib
import hmac
import json
import os
import time
import uuid

import requests

ADDON = "tarjim@indicators.sa"
UNKNOWN = 404  # Mozilla holds nothing under this number
URL = "https://addons.mozilla.org/api/v5/addons/addon/{addon}/versions/v{version}/"


def part(data: dict[str, object] | bytes) -> bytes:
    raw = data if isinstance(data, bytes) else json.dumps(data, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=")


def token() -> str:
    now = int(time.time())
    claims = {"iss": os.environ["AMO_JWT_ISSUER"], "jti": uuid.uuid4().hex,
              "iat": now, "exp": now + 60}
    signed = part({"alg": "HS256", "typ": "JWT"}) + b"." + part(claims)
    mac = hmac.new(os.environ["AMO_JWT_SECRET"].encode(), signed, hashlib.sha256).digest()
    return (signed + b"." + part(mac)).decode()


def free(version: str) -> bool:
    """True when Mozilla holds no add-on under this number (it answers 404)."""
    answer = requests.get(URL.format(addon=ADDON, version=version),
                          headers={"Authorization": f"JWT {token()}"}, timeout=30)
    if answer.status_code not in (200, UNKNOWN):
        raise RuntimeError(f"Mozilla answered {answer.status_code} for {version}")
    return answer.status_code == UNKNOWN
