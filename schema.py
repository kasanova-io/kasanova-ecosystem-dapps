"""Listing contract; operational controls are not accepted from contributors."""

import ipaddress
import re
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

def public_https_url(value: str) -> str:
    """Validate links without requesting contributor-controlled destinations."""
    uri = urlsplit(value)
    host = (uri.hostname or "").rstrip(".")
    host = host.encode("idna").decode("ascii").rstrip(".")
    if (
        uri.scheme != "https"
        or not host
        or uri.username is not None
        or uri.password is not None
        or any(ord(char) <= 32 or ord(char) == 127 for char in value)
        or "\\" in value
        or "%" in host
        or "." not in host
        or host.lower().endswith((".localhost", ".local", ".internal"))
    ):
        raise ValueError("A public HTTPS URL without credentials is required")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if (address is not None and not address.is_global) or (
        address is None
        and re.fullmatch(r"(?:[0-9]+|0[xX][0-9a-fA-F]*)", host.rsplit(".", 1)[-1])
    ):
        raise ValueError("Private IP addresses are not allowed")
    _ = uri.port
    return value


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


