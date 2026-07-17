import hashlib


def generate_hash(title: str, body: str) -> str:

    content = (
        title.strip()
        + "\n"
        + body.strip()
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()