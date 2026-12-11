#!/usr/bin/env python3
# coldboot: zero-touch Proxmox VE installs from a USB stick.
# Asks the questions for one node and checks each answer before it is used.

import configparser
import ipaddress
import string
from pathlib import Path
from typing import Optional

# Saved answers live next to this script, so it works from any folder.
CONFIGS = Path(__file__).parent / "configs"


# Takes a question and an optional default. Enter takes the default; with no default, an answer
# is required. Returns the answer.
def ask(prompt: str, default: Optional[str] = None) -> str:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        answer = input(f"{prompt}{suffix}: ").strip()
        if answer:
            return answer
        if default is not None:
            return default


# Takes an IP address with a prefix, like 192.0.2.10/24. Returns True if it is valid, False if not.
def valid_cidr(text: str) -> bool:
    try:
        return str(ipaddress.IPv4Interface(text)) == text
    except ValueError:
        return False


# Takes a hostname. Returns True if it is letters, digits and hyphens, 1 to 63 characters, with no
# hyphen at the start or end. Returns False if not.
def valid_hostname(text: str) -> bool:
    allowed = set(string.ascii_letters + string.digits + "-")
    return (
        1 <= len(text) <= 63
        and set(text) <= allowed
        and not text.startswith("-")
        and not text.endswith("-")
    )


# Takes the node name and its answers, writes them to configs/<name>.ini. Returns nothing.
def save_config(name: str, answers: dict) -> None:
    path = CONFIGS / f"{name}.ini"
    path.parent.mkdir(parents=True, exist_ok=True)
    cfg = configparser.ConfigParser()
    cfg["node"] = answers
    with open(path, "w") as f:
        cfg.write(f)


# Takes the node name. Returns its saved answers as a dict, or an empty dict if there are none.
def load_config(name: str) -> dict:
    path = CONFIGS / f"{name}.ini"
    cfg = configparser.ConfigParser()
    cfg.read(path)
    if "node" not in cfg:
        return {}
    return dict(cfg["node"])

