import re
import ipaddress
from urllib.parse import urlsplit
import tldextract


class InvalidURLError(ValueError):
    pass


MAX_LEN = 2048


def normalize_url(raw):
    
    # - Check input type it must be a string
    # isinstance checks whether the value belongs to certin type (string in this case)
    if not isinstance(raw, str):
        raise InvalidURLError("URL must be a string")
    #Remove surrounding spaces
    txt=raw.strip()
    #- Check the emptiness 
    if not txt:
        raise InvalidURLError("URL must be not empty")
    # - Check maximum length
    if len(txt) > MAX_LEN:
        raise InvalidURLError("URL exceeds maximum length")
    # - Add https:// if missing
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", txt):
        txt = "https://" + txt
    # - Parse the URL safely
    try:
        parsed = urlsplit(txt)
        hostname = parsed.hostname
    except ValueError as e:
        raise InvalidURLError("Malformed URL") from e
    # - Allow only HTTP and HTTPS
    if parsed.scheme not in ("http", "https"):
        raise InvalidURLError("Only HTTP and HTTPS URLs are allowed")
    # Validate hostname
    if not hostname:
        raise InvalidURLError("The url must contain a host")
    if any(c.isspace() for c in hostname):
        raise InvalidURLError("The hostname cannot contain space")
  # - Accept a valid IP address or a domain with a suffix
    try:
        #the host should be a valid ip adress
        ipaddress.ip_address(hostname)
        valid_host = True
    except ValueError:
        extracted = tldextract.extract(hostname)
        #Or a valid tldextract suffix
        valid_host = bool(extracted.suffix)

    if not valid_host:
        raise InvalidURLError("Invalid hostname")

    #- Return normalized URL
    return txt