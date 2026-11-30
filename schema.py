"""Listing contract; operational controls are not accepted from contributors."""

import ipaddress
import re
from typing import Annotated, Literal
from urllib.parse import urlsplit, urlunsplit

import idna
from pydantic import BaseModel, ConfigDict, Field, field_validator

def public_https_url(value: str) -> str:
    """Validate and canonicalize links without requesting their destinations."""
    uri = urlsplit(value)
    host = (uri.hostname or "").rstrip(".")
    if (
        uri.scheme != "https"
        or not host
        or uri.username is not None
        or uri.password is not None
        or any(ord(char) <= 32 or ord(char) == 127 for char in value)
        or "\\" in value
        or "%" in host
    ):
        raise ValueError("A public HTTPS URL without credentials is required")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
        # Match browsers' non-transitional UTS #46 mapping, including ß.
        host = idna.encode(host, uts46=True, std3_rules=True).decode("ascii").rstrip(".")
    host = host.lower()
    if address is not None:
        if not address.is_global:
            raise ValueError("Private IP addresses are not allowed")
        host = address.compressed
    elif (
        "." not in host
        or host.endswith((".localhost", ".local", ".internal"))
        or re.fullmatch(r"(?:[0-9]+|0[xX][0-9a-fA-F]*)", host.rsplit(".", 1)[-1])
    ):
        raise ValueError("A public HTTPS hostname is required")
    authority = f"[{host}]" if address is not None and address.version == 6 else host
    if uri.port is not None and uri.port != 443:
        authority += f":{uri.port}"
    canonical = urlunsplit((uri.scheme, authority, uri.path, uri.query, uri.fragment))
    if len(canonical) > 2048:
        raise ValueError("URL exceeds 2048 characters after hostname normalization")
    return canonical


class CommunityDapp(BaseModel):
    """Contributors supply metadata; operational controls stay private."""

    model_config = ConfigDict(extra="forbid", strict=True)
    id: Annotated[str, Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=64)]
    name: Annotated[str, Field(min_length=1, max_length=80)]
    description: Annotated[str, Field(min_length=1, max_length=240)]
    url: Annotated[str, Field(max_length=2048)]
    icon_url: Annotated[str, Field(max_length=2048)] = ""
    dev_url: Annotated[str, Field(max_length=2048)] = ""
    category: Annotated[str, Field(pattern=r"^[a-z][a-z0-9-]{0,39}$")]
    layer: Literal["l1", "l2"]

    @field_validator("url", "icon_url", "dev_url")
    @classmethod
    def validate_url(cls, value: str, info):
        return public_https_url(value) if value or info.field_name == "url" else value

    @field_validator("name", "description")
    @classmethod
    def validate_text(cls, value: str):
        if value != value.strip() or any(ord(char) < 32 for char in value):
            raise ValueError("Use trimmed plain text")
        return value


class CatalogDocument(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal[1]
    dapps: Annotated[list[CommunityDapp], Field(max_length=500)]

    @field_validator("dapps")
    @classmethod
    def unique_entries(cls, entries):
        ids = [entry.id for entry in entries]
        urls = [entry.url.rstrip("/").lower() for entry in entries]
        if len(set(ids)) != len(ids) or len(set(urls)) != len(urls):
            raise ValueError("Duplicate dapp ID or URL")
        return entries


