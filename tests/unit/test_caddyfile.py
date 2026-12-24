"""The VM reverse proxy must publish the routes the Desktop App calls, and only those."""

import re
from pathlib import Path

CADDYFILE = Path(__file__).resolve().parents[2] / "deploy" / "vm" / "Caddyfile"


def test_proxy_publishes_exactly_the_client_facing_routes():
    routes = re.findall(r"^\s*handle (/\S*) \{", CADDYFILE.read_text(encoding="utf-8"), re.MULTILINE)

    assert sorted(routes) == ["/health", "/speak", "/voice-context", "/voices"]
