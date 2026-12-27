"""Create ADMIN_PASSWORD_HASH for the dashboard without storing plaintext."""

import base64
import getpass
import hashlib
import secrets

password = getpass.getpass("Dashboard password: ")
if len(password) < 14:
    raise SystemExit("Use at least 14 characters.")
salt = secrets.token_urlsafe(18)
digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 310_000)
encoded = base64.urlsafe_b64encode(digest).decode()
print("pbkdf2_sha256$310000$" + salt + "$" + encoded)
