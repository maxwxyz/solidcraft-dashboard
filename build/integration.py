"""Integration claims identify review candidates. Issue closure needs independent evidence."""
import re

_SCX = re.compile(
    r"^(?:Merged (?:as|in) (?:commit )?`?[0-9a-f]{7,40}\b"
    r"|This is (?:on|in) `?main`? now(?:,? as\b|:|\.)"
    r"|(?:Merged into `?main`?|Merged, thank you|This is merged)\b)",
    re.IGNORECASE,
)


def integriert(repo, kommentar):
    autor = (kommentar.get("author") or {}).get("login")
    text = (kommentar.get("body") or "").lstrip()
    if repo == "tangency-labs/scx":
        return autor == "brett19" and bool(_SCX.match(text))
    return bool(autor and autor != "maxwxyz" and text.startswith(
        ("Merged into main", "Merged, thank you", "This is merged")
    ))


def gelandet(repo, pr):
    return pr["state"] == "MERGED" or (
        pr["state"] == "CLOSED"
        and any(integriert(repo, c) for c in pr["comments"]["nodes"])
    )
