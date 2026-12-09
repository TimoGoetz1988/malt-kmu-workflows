"""JSON-Schema-Gate mit deterministischem Fallback ohne Zusatzpaket."""
import json
from pathlib import Path
from typing import Any, Dict, List

try:
    import jsonschema

    HAS_JSONSCHEMA = True
except ImportError:  # Minimalumgebung: eigener, kleiner Validator
    HAS_JSONSCHEMA = False


def load_schema(schema_path: Path) -> Dict[str, Any]:
    with schema_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _fallback_validate(payload: Any, schema: Dict[str, Any], path: str = "root") -> List[str]:
    errors: List[str] = []
    expected_type = schema.get("type")
    if expected_type == "object":
        if not isinstance(payload, dict):
            return [f"{path}: Erwartet object, erhalten {type(payload).__name__}"]
        for req in schema.get("required", []):
            if req not in payload:
                errors.append(f"{path}: Pflichtfeld '{req}' fehlt")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in payload:
                if key not in props:
                    errors.append(f"{path}: Unzulaessiges Feld '{key}'")
        for key, prop_schema in props.items():
            if key in payload:
                errors.extend(_fallback_validate(payload[key], prop_schema, f"{path}.{key}"))
    elif expected_type == "array":
        if not isinstance(payload, list):
            return [f"{path}: Erwartet array, erhalten {type(payload).__name__}"]
        item_schema = schema.get("items")
        if item_schema:
            for idx, item in enumerate(payload):
                errors.extend(_fallback_validate(item, item_schema, f"{path}[{idx}]"))
    elif expected_type == "string":
        if not isinstance(payload, str):
            errors.append(f"{path}: Erwartet string")
        elif "enum" in schema and payload not in schema["enum"]:
            errors.append(f"{path}: Wert '{payload}' nicht in {schema['enum']}")
    elif expected_type == "number":
        if not isinstance(payload, (int, float)) or isinstance(payload, bool):
            errors.append(f"{path}: Erwartet number")
    elif expected_type == "integer":
        if not isinstance(payload, int) or isinstance(payload, bool):
            errors.append(f"{path}: Erwartet integer")
    elif expected_type == "boolean":
        if not isinstance(payload, bool):
            errors.append(f"{path}: Erwartet boolean")
    return errors


def validate_payload(payload: Dict[str, Any], schema_path: Path) -> Dict[str, Any]:
    schema = load_schema(schema_path)
    if HAS_JSONSCHEMA:
        try:
            jsonschema.validate(instance=payload, schema=schema)
            return {"valid": True, "engine": "jsonschema", "errors": []}
        except jsonschema.ValidationError as exc:
            return {"valid": False, "engine": "jsonschema", "errors": [exc.message]}
    errors = _fallback_validate(payload, schema)
    return {"valid": len(errors) == 0, "engine": "fallback", "errors": errors}
