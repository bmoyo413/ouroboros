#!/usr/bin/env python3
# coldboot: zero-touch Proxmox VE installs from a USB stick.
# Asks the questions for one node and checks each answer before it is used.

import ipaddress
import string
from typing import Optional


# Enter takes the default. With no default, an answer is required.
def ask(prompt: str, default: Optional[str] = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        answer = input(f"{prompt}{suffix}: ").strip()
        if answer:
            return answer
        if default is not None:
            return default


# Checks the IP address. It needs a prefix, like 192.0.2.10/24.
def valid_cidr(text: str) -> bool:
    try:
        return str(ipaddress.IPv4Interface(text)) == text
    except ValueError:
        return False


# Letters, digits and hyphens, 1 to 63 characters, no hyphen at start or end.
def valid_hostname(text: str) -> bool:
    allowed = set(string.ascii_letters + string.digits + "-")
    return (
        1 <= len(text) <= 63
        and set(text) <= allowed
        and not text.startswith("-")
        and not text.endswith("-")
    )
