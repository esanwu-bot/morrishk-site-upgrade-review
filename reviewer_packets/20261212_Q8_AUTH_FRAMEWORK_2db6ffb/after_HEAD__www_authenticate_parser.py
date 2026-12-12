"""Minimal `WWW-Authenticate` syntax parser (test-side only).

AC-11 requires syntactic validation of the fully serialized header value
with a parser — quote closure, comma separation, duplicate parameter names,
and RFC 9110 / RFC 6750 value syntax — not just a substring search for CR
and LF.

This parser implements exactly the subset of RFC 9110 §11.6.1 that the
contract emits (`scheme 1*SP #auth-param`, with `quoted-string` values), and
it is intentionally strict about the properties contract v4 §2.5 fixes:

  - no control characters anywhere in the value (including CR and LF);
  - `quoted-string` must be closed, and may not contain `"` or `\\`
    unescaped (contract §2.5 forbids them outright, so an escaped form is
    also rejected);
  - parameter names must not repeat within one challenge.

It is a test utility, not production code, and is not imported by `src/`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# RFC 9110 token characters.
_TOKEN_CHARS = set(
    "!#$%&'*+-.^_`|~0123456789"
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
)

_TOKEN_PREFIX = re.compile(r"[!#$%&'*+\-.^_`|~0-9A-Za-z]+")


class WwwAuthenticateSyntaxError(ValueError):
    """The header value is not a syntactically valid challenge list."""


@dataclass(frozen=True)
class Challenge:
    scheme: str
    params: tuple[tuple[str, str], ...]

    def as_dict(self) -> dict[str, str]:
        return dict(self.params)


def _reject_control_characters(value: str) -> None:
    for char in value:
        code = ord(char)
        if code < 0x20 or code == 0x7F:
            raise WwwAuthenticateSyntaxError(
                f"control character U+{code:04X} is not allowed in a challenge"
            )


def _parse_quoted_string(value: str, start: int) -> tuple[str, int]:
    """Parse a `quoted-string` starting at `start` (which must be `"`)."""

    assert value[start] == '"'
    index = start + 1
    collected: list[str] = []
    while index < len(value):
        char = value[index]
        if char == '"':
            return "".join(collected), index + 1
        if char == "\\":
            raise WwwAuthenticateSyntaxError(
                "backslash escapes are not allowed in contract challenge values"
            )
        code = ord(char)
        if code < 0x20 or code > 0x7E:
            raise WwwAuthenticateSyntaxError(
                f"character U+{code:04X} is not printable ASCII"
            )
        collected.append(char)
        index += 1
    raise WwwAuthenticateSyntaxError("unterminated quoted-string")


def _parse_token(value: str, start: int) -> tuple[str, int]:
    if start >= len(value) or value[start] not in _TOKEN_CHARS:
        raise WwwAuthenticateSyntaxError(f"expected a token at offset {start}")
    index = start
    while index < len(value) and value[index] in _TOKEN_CHARS:
        index += 1
    return value[start:index], index


def _skip_spaces(value: str, start: int) -> int:
    index = start
    while index < len(value) and value[index] == " ":
        index += 1
    return index


def parse_www_authenticate(value: str) -> list[Challenge]:
    """Parse a header value into challenges; raises on any syntax problem."""

    _reject_control_characters(value)
    if not value:
        raise WwwAuthenticateSyntaxError("empty challenge value")

    challenges: list[Challenge] = []
    scheme, index = _parse_token(value, 0)
    index = _skip_spaces(value, index)
    params: list[tuple[str, str]] = []
    seen: set[str] = set()

    while index < len(value):
        if value[index] == ",":
            raise WwwAuthenticateSyntaxError(
                f"unexpected ',' at offset {index} (empty parameter)"
            )

        name, index = _parse_token(value, index)
        after_name = _skip_spaces(value, index)

        if after_name >= len(value) or value[after_name] != "=":
            # A token that is not followed by '=' starts the next challenge.
            challenges.append(Challenge(scheme, tuple(params)))
            scheme = name
            params, seen = [], set()
            index = after_name
            continue

        index = after_name + 1
        if index < len(value) and value[index] == '"':
            param_value, index = _parse_quoted_string(value, index)
        else:
            param_value, index = _parse_token(value, index)

        lowered = name.lower()
        if lowered in seen:
            raise WwwAuthenticateSyntaxError(
                f"duplicate parameter name {name!r} in one challenge"
            )
        seen.add(lowered)
        params.append((name, param_value))

        index = _skip_spaces(value, index)
        if index < len(value):
            if value[index] != ",":
                raise WwwAuthenticateSyntaxError(
                    f"expected ',' between parameters at offset {index}"
                )
            index = _skip_spaces(value, index + 1)
            if index >= len(value):
                raise WwwAuthenticateSyntaxError("trailing comma")

    challenges.append(Challenge(scheme, tuple(params)))
    return challenges
