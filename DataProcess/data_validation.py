# -*- coding: utf-8 -*-
import json
import commentjson
import hjson
import pyjson5
import toml
import yaml
from lxml import etree
import re
import pandas as pd

# ========== XML preprocess ==========
_AMP_RAW_RE = re.compile(r'&(?!#?\w+;)')
_TAG_SPLIT_RE = re.compile(r'(<[^>]+>)', flags=re.DOTALL)
_ATTR_RE = re.compile(r'([\w:.-]+\s*=\s*)(\".*?\"|\'.*?\')', flags=re.DOTALL)

def escape_amp(s: str) -> str:
    return _AMP_RAW_RE.sub("&amp;", s)

def _strip_xml_decl(s: str) -> str:
    return re.sub(r'<\?xml[^>]*>', '', s, flags=re.IGNORECASE).lstrip()

def _wrap_with_root_if_missing(cleaned: str) -> str:
    return f"<_wrap_root>\n{cleaned}\n</_wrap_root>"

def _escape_text_segment(txt: str) -> str:
    txt = escape_amp(txt)
    return txt.replace("<", "&lt;").replace(">", "&gt;")

def _escape_attr_value(val_quoted: str) -> str:
    quote = '"' if val_quoted.startswith('"') else "'"
    val = val_quoted[1:-1]
    val = escape_amp(val).replace("<", "&lt;").replace(">", "&gt;")
    return f'{quote}{val}{quote}'

def _escape_in_tag(tag: str) -> str:
    def repl(m): return m.group(1) + _escape_attr_value(m.group(2))
    return _ATTR_RE.sub(repl, tag)

def _preprocess_xml_safe(code: str) -> str:
    if code is None: code = ""
    if not isinstance(code, str): code = str(code)
    s = code.replace("\r\n", "\n").replace("\r", "\n")
    s = _strip_xml_decl(s)
    parts = _TAG_SPLIT_RE.split(s)
    return "".join(
        _escape_text_segment(p) if i % 2 == 0 else _escape_in_tag(p)
        for i, p in enumerate(parts)
    ).strip()

# ========== Validators ==========
def validate_strict_json(code):
    if not code or str(code).strip() == "": return 0
    try: json.loads(code); return 1
    except: return 0

def validate_strict_json5(code):
    if not code or str(code).strip() == "": return 0
    try: pyjson5.decode(code); return 1
    except: return 0

def validate_strict_jsonc(code, allow_trailing_commas=True):
    if not code or str(code).strip() == "": return 0
    try:
        if not allow_trailing_commas and ",}" in code:
            return 0
        commentjson.loads(code); return 1
    except: return 0

def validate_strict_hjson(code):
    if not code or str(code).strip() == "": return 0
    try: hjson.loads(code); return 1
    except Exception as e:
        return 1 if "Found whitespace in your key name" in str(e) else 0

def validate_strict_yaml(code):
    if not code or str(code).strip() == "": return 0
    try: yaml.safe_load(code); return 1
    except: return 0

def validate_strict_toml(code):
    if not code or str(code).strip() == "": return 0
    try: toml.loads(code); return 1
    except: return 0

def validate_strict_xml(code, allow_missing_root: bool = True):
    if not code or str(code).strip() == "": return 0
    try:
        cleaned = _preprocess_xml_safe(code)
        parser = etree.XMLParser(recover=False, resolve_entities=False)
        etree.fromstring(cleaned.encode("utf-8"), parser=parser)
        return 1
    except etree.XMLSyntaxError as e:
        if not allow_missing_root: return 0
        if any(h in str(e) for h in [
            "Extra content at the end of the document",
            "Start tag expected",
            "Content not allowed in prolog"
        ]):
            try:
                wrapped = _wrap_with_root_if_missing(cleaned)
                parser = etree.XMLParser(recover=False, resolve_entities=False)
                etree.fromstring(wrapped.encode("utf-8"), parser=parser)
                return 1
            except: return 0
        return 0
    except: return 0

# ========== Main runner ==========
def run_all_validation(df, format_col="format", code_col="answer"):
    """
    Run strict validation for multiple formats.
    Returns a new DataFrame with strict_parse column.
    """
    df = df.copy()
    df[code_col] = df[code_col].fillna("")

    validators = {
        "json": validate_strict_json,
        "json5": validate_strict_json5,
        "jsonc": validate_strict_jsonc,
        "hjson": validate_strict_hjson,
        "yaml": validate_strict_yaml,
        "xml": validate_strict_xml,
        "toml": validate_strict_toml,
    }

    df["strict_parse"] = [
        validators.get(str(fmt).lower(), lambda x: 0)(code)
        for fmt, code in zip(df[format_col], df[code_col])
    ]
    return df[['participantId', 'format', 'task', 'strict_parse']]
