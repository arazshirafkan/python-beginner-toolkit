"""Bounded JSON/YAML/XML inspection helpers for developer workflows."""

from __future__ import annotations

import re
from importlib import import_module
from pathlib import Path
from dataclasses import dataclass

from python_toolkit.core.errors import ValidationError

MAX_DOCUMENT_BYTES = 1_000_000
MAX_XML_ELEMENTS = 100_000


@dataclass(frozen=True, slots=True)
class XMLSummary:
    root_tag: str
    element_count: int
    attribute_count: int


def validate_yaml(text: str) -> object:
    """Parse YAML with PyYAML's safe loader; PyYAML is an optional dependency."""
    if len(text.encode("utf-8")) > MAX_DOCUMENT_BYTES:
        raise ValidationError("YAML document exceeds the 1 MB inspection limit.")
    try:
        yaml = import_module("yaml")
    except ImportError as error:
        raise ValidationError(
            "YAML support requires the optional 'yaml' extra: "
            "pip install python-beginner-toolkit[yaml]."
        ) from error
    safe_load = getattr(yaml, "safe_load")
    yaml_error = getattr(yaml, "YAMLError")
    try:
        return safe_load(text)
    except yaml_error as error:
        raise ValidationError(f"Invalid YAML: {error}") from error


def inspect_xml(text: str) -> XMLSummary:
    """Parse a bounded XML document while rejecting DTD and entity declarations."""
    if len(text.encode("utf-8")) > MAX_DOCUMENT_BYTES:
        raise ValidationError("XML document exceeds the 1 MB inspection limit.")
    if re.search(r"<!\s*(DOCTYPE|ENTITY)\b", text, flags=re.IGNORECASE):
        raise ValidationError("XML DTD and entity declarations are not supported.")
    try:
        defused_et = import_module("defusedxml.ElementTree")
        defused_common = import_module("defusedxml.common")
    except ImportError as error:
        raise ValidationError(
            "XML support requires the optional 'xml' extra: "
            "pip install python-beginner-toolkit[xml]."
        ) from error
    fromstring = getattr(defused_et, "fromstring")
    parse_error = getattr(defused_et, "ParseError")
    defused_error = getattr(defused_common, "DefusedXmlException")
    try:
        root = fromstring(text)
    except (parse_error, defused_error) as error:
        raise ValidationError(f"Invalid XML or unsafe XML: {error}") from error
    elements = list(root.iter())
    if len(elements) > MAX_XML_ELEMENTS:
        raise ValidationError("XML document exceeds the element-count limit.")
    return XMLSummary(
        root_tag=root.tag,
        element_count=len(elements),
        attribute_count=sum(len(item.attrib) for item in elements),
    )



def _read_document(path: str | Path, kind: str) -> str:
    target = Path(path).expanduser()
    if target.is_symlink() or not target.is_file():
        raise ValidationError(f"{kind} path must be an existing non-symlink file.")
    try:
        if target.stat().st_size > MAX_DOCUMENT_BYTES:
            raise ValidationError(f"{kind} document exceeds the 1 MB inspection limit.")
        return target.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValidationError(f"Unable to read {kind} document: {error}") from error


def inspect_xml_file(path: str | Path) -> XMLSummary:
    """Read and inspect an XML file without resolving DTD or entity declarations."""
    return inspect_xml(_read_document(path, "XML"))


def validate_yaml_file(path: str | Path) -> object:
    """Read and safely parse a YAML file using the optional YAML extra."""
    return validate_yaml(_read_document(path, "YAML"))
