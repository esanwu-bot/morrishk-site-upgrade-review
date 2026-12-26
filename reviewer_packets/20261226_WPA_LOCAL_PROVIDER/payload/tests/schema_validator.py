"""Strict JSON Schema subset validator for OpenAPI 3.1 candidate tests.

Supports the constructs used by the candidate schemas we validate against:
$ref (local JSON pointer), allOf, type (incl. list and 'null', bool/int strictness),
const, enum, pattern, minLength, maxLength, format=date-time, minimum, maximum,
required, properties, additionalProperties (boolean), items.

No external schema dependencies and NO relaxing of candidate schemas.
"""

from datetime import datetime
import re
from typing import Any, Mapping


class SchemaValidationError(AssertionError):
    pass


def _resolve_pointer(spec: Mapping[str, Any], ref: str) -> Any:
    if not ref.startswith("#/"):
        raise SchemaValidationError(f"Only local refs supported, got {ref}")
    node: Any = spec
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        node = node[part]
    return node


def _matches_type(value: Any, type_name: str) -> bool:
    if type_name == "object":
        return isinstance(value, Mapping)
    if type_name == "array":
        return isinstance(value, list)
    if type_name == "string":
        return isinstance(value, str)
    if type_name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if type_name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if type_name == "boolean":
        return isinstance(value, bool)
    if type_name == "null":
        return value is None
    raise SchemaValidationError(f"Unsupported schema type: {type_name}")


def validate_schema(
    instance: Any,
    schema: Mapping[str, Any],
    spec: Mapping[str, Any],
    path: str = "$",
) -> list[str]:
    """Return list of validation error strings (empty list means valid)."""
    errors: list[str] = []

    if "$ref" in schema:
        target = _resolve_pointer(spec, schema["$ref"])
        errors.extend(validate_schema(instance, target, spec, path))

    if "allOf" in schema:
        for idx, sub in enumerate(schema["allOf"]):
            errors.extend(validate_schema(instance, sub, spec, f"{path}<allOf[{idx}]>"))

    if "type" in schema:
        t = schema["type"]
        t_list = t if isinstance(t, list) else [t]
        if not any(_matches_type(instance, name) for name in t_list):
            return errors + [f"{path}: expected type {t}, got {type(instance).__name__}"]

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in enum {schema['enum']!r}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: len {len(instance)} < minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: len {len(instance)} > maxLength {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: {instance!r} fails pattern {schema['pattern']}")
        if schema.get("format") == "date-time":
            try:
                datetime.fromisoformat(instance.replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"{path}: {instance!r} invalid date-time")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")

    if isinstance(instance, Mapping):
        for req in schema.get("required", []):
            if req not in instance:
                errors.append(f"{path}: missing required property {req!r}")
        props = schema.get("properties", {})
        for key, value in instance.items():
            if key in props:
                errors.extend(validate_schema(value, props[key], spec, f"{path}.{key}"))
        if schema.get("additionalProperties") is False:
            allowed = _collect_allof_properties(schema, spec)
            for key in instance:
                if key not in allowed:
                    errors.append(f"{path}: additional property {key!r} forbidden")

    if isinstance(instance, list) and "items" in schema:
        item_schema = schema["items"]
        for idx, item in enumerate(instance):
            errors.extend(validate_schema(item, item_schema, spec, f"{path}[{idx}]"))

    return errors


def _collect_allof_properties(schema: Mapping[str, Any], spec: Mapping[str, Any]) -> set[str]:
    names: set[str] = set(schema.get("properties", {}).keys())
    for sub in schema.get("allOf", []):
        resolved = _resolve_pointer(spec, sub["$ref"]) if "$ref" in sub else sub
        names |= set(resolved.get("properties", {}).keys())
    return names


def assert_valid_schema(
    instance: Any, component_schema_name: str, spec: Mapping[str, Any]
) -> None:
    schema = spec["components"]["schemas"][component_schema_name]
    errs = validate_schema(instance, schema, spec)
    if errs:
        raise SchemaValidationError(
            f"Schema validation failed for {component_schema_name}:\n  " + "\n  ".join(errs)
        )
