"""HTTP transport loaded only when retrieving official model evidence."""

import os
from pathlib import Path
import ssl
import sys
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener


class OfficialRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        if urlparse(newurl).scheme != "https" or urlparse(newurl).hostname != urlparse(request.full_url).hostname:
            raise URLError("Nonofficial redirect blocked")
        return super().redirect_request(request, response, code, message, headers, newurl)


def fetch_official(url):
    request = Request(url, headers={"User-Agent": "Playbook-read-only-evidence/1", "Accept": "text/html"})
    handlers = [OfficialRedirect()]
    # Framework Python can ship without its optional CA bundle on macOS.
    if (sys.platform == "darwin" and "SSL_CERT_FILE" not in os.environ and "SSL_CERT_DIR" not in os.environ
            and not ssl.get_default_verify_paths().cafile and Path("/etc/ssl/cert.pem").is_file()):
        handlers.append(HTTPSHandler(context=ssl.create_default_context(cafile="/etc/ssl/cert.pem")))
    with build_opener(*handlers).open(request, timeout=20) as response:
        if urlparse(response.url).hostname != urlparse(url).hostname:
            raise ValueError("Nonofficial redirect")
        content = response.read(2_000_001)
        if len(content) > 2_000_000:
            raise ValueError("Source exceeds bounded retrieval")
        return content.decode("utf-8")
