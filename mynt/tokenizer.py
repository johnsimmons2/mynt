"""Tokenization utilities for the Mynt language."""

import re
from typing import List, Tuple

Token = Tuple[str, str]

__all__ = ["Token", "tokenize_mfile_to_json"]


def _compile_token_regex():
    token_specification = [
        ("COMMENT", r"\\/\\/.*"),
        ("STRING", r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'"),
        ("NUMBER", r"\d+(?:\.\d+)?[st]?"),
        ("KEYWORD", r"\b(?:load|main|run|delay|if|else|after|when|important|from|and|or|events)\b"),
        ("PRIMITIVE", r"\b(?:score|number|zombie|pig|chicken|enderman)\b"),
        ("ID", r"[#$]?\$?[A-Za-z_][A-Za-z0-9_\-]*"),
        ("SYMBOL", r"==|!=|<=|>=|\*\*|@a|@e|@p|@s|\||[+\-*/<>{}()[\].,:=]"),
        ("NEWLINE", r"\n"),
        ("SKIP", r"[ \t\r]+"),
        ("MISMATCH", r"."),
    ]
    return re.compile("|".join(f"(?P<{name}>{regex})" for name, regex in token_specification))


TOKEN_REGEX = _compile_token_regex()


def tokenize_mfile_to_json(mfile: str):
    """Tokenize a Mynt source string into a normalized token list and metadata."""
    tokens: List[Token] = []
    line = 1
    last_newline_index = -1
    for match in TOKEN_REGEX.finditer(mfile):
        kind = match.lastgroup
        value = match.group()
        if kind is None:
            continue
        column = match.start() - last_newline_index
        if kind == "NEWLINE":
            tokens.append(("EOL", "\n"))
            line += 1
            last_newline_index = match.start()
            continue
        if kind in ["SKIP", "COMMENT"]:
            continue
        if kind == "MISMATCH":
            raise SyntaxError(f"Unexpected character {value!r} on line {line}, column {column}")
        tokens.append((kind, value))

    tokens.append(("EOF", "EOF"))

    configuration = {
        "keywords": sorted({token[1] for token in tokens if token[0] == "KEYWORD"}),
        "identifiers": sorted({token[1] for token in tokens if token[0] == "ID"}),
        "numbers": sorted({token[1] for token in tokens if token[0] == "NUMBER"}),
        "tokens": tokens,
    }

    return configuration
