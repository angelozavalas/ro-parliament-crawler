"""Drop-in replacement for framework.core.navigation.Browser that uses requests.

The original Browser starts a headless Firefox (Selenium + geckodriver) for every
page. The cdep.ro transcript pages are rendered on the server, so a plain HTTP
request should return the same HTML. Use this when Firefox/geckodriver are not
available, or simply to crawl faster.

Usage: in framework/core/navigation.py, replace the Browser class with
    from framework.core.navigation_requests import Browser
(or set the environment variable CRAWLER_BACKEND=selenium to keep Firefox).
"""
import logging
import time

import requests
from lxml import html

HEADERS = {"User-Agent": "ParlaMint-RO-crawler (university research project)"}


def decode_page(response):
    """Decode a cdep.ro page to text: header charset, else UTF-8, else Windows-1250."""
    content_type = response.headers.get("content-type", "").lower()
    if "charset=" in content_type:
        charset = content_type.split("charset=")[-1].split(";")[0].strip()
        try:
            return response.content.decode(charset)
        except (LookupError, UnicodeDecodeError):
            pass
    try:
        return response.content.decode("utf-8")
    except UnicodeDecodeError:
        return response.content.decode("cp1250", errors="replace")


class Browser:
    """Load page markup from URLs with plain HTTP requests."""

    def __init__(self, delay=1.0, timeout=30, retries=3):
        self.delay = delay
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
        self.session.headers.update(HEADERS)

    def load_page(self, url):
        """Request the page and return the parsed HTML tree."""
        logging.info("Navigating to {}.".format(url))
        last_error = None
        for attempt in range(1, self.retries + 1):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                time.sleep(self.delay)  # be polite to cdep.ro
                return html.fromstring(decode_page(response))
            except requests.RequestException as e:
                last_error = e
                logging.warning("Attempt %s for %s failed: %s", attempt, url, e)
                time.sleep(self.delay * 2 * attempt)
        raise last_error
