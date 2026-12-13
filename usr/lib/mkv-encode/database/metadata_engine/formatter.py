from typing import Any, cast


# DATA CONTAINER SUBSYSTEM: UNIT CONVENTION FORMATTING & REGISTRY
# This utility evaluates target paths and leaf keys against configured unit definitions,
# supporting exact path matches, dot-notated tail matches, and leaf-key fallbacks with
# floating-point precision rounding, compact spacing control, and standardized unit suffixes.
# [>] EXECUTING UNIT FORMATTING PIPELINE
def apply_unit_formatting(
    target_path: str,
    value: Any,
    unit_configs: list[dict[str, list[str] | str | bool]] | None,
) -> Any:
    """
    Appends units to values based on the target path or leaf key according to unit configurations,
    evaluating exact path matches, tail/suffix matches, and backward-compatible leaf fallbacks.

    Args:
        target_path (str): The full dot-notated destination path or terminal leaf key name.
        value (Any): The value to format.
        unit_configs (list[dict[str, list[str] | str | bool]] | None): A list of dictionaries defining units
            for specific paths or keys (e.g., [{'keys': ['subtitle.bitrate', 'bitrate'], 'unit': 'kb/s', 'compact': False}]).

    Returns:
        Any: The formatted value with unit suffix or the original value if no match/null.
    """
    # FORMATTING GATE: ATOMIC SIGNAL VALIDATION
    # Bypasses transformation if no configurations exist or if the value is null/empty.
    # [>] EVALUATING FORMATTING ELIGIBILITY
    if not unit_configs or value in [None, ""]:
        return value

    # TERMINAL LEAF EXTRACTION
    # Isolates the final path segment to support backward-compatible leaf-level fallbacks.
    leaf_key: str = target_path.split(".")[-1]

    # CONFIGURATION TRAVERSAL: HIERARCHICAL RULE-BASED MATCHING
    # Iterates through unit definitions to evaluate path affinity using a three-tier check:
    # 1. Exact full-path match
    # 2. Dot-notated tail/suffix match
    # 3. Terminal leaf-key fallback
    # [>] SCANNING UNIT REGISTRY
    for config in unit_configs:
        target_keys = config.get("keys", [])
        unit = config.get("unit", "")
        formula = config.get("formula", "")
        compact = bool(config.get("compact", False))

        if not isinstance(target_keys, list):
            continue

        # AFFINITY MATCH: PATH & LEAF VERIFICATION
        # Evaluates each configured key/path pattern against the inbound target_path.
        matched = False
        for pattern in target_keys:
            # TIER 1: EXACT FULL-PATH MATCH
            # Matches when the configured pattern equals the entire target_path (e.g., 'subtitle.bitrate').
            if target_path == pattern:
                matched = True
                break

            # TIER 2: TAIL / SUFFIX MATCH
            # Matches when target_path ends with the dot-prefixed pattern (e.g., 'streams.0.subtitle.bitrate' ends with '.subtitle.bitrate').
            if target_path.endswith(f".{pattern}"):
                matched = True
                break

            # TIER 3: LEAF FALLBACK (BACKWARD COMPATIBILITY)
            # Matches simple leaf keys without dot delimiters against the extracted terminal leaf_key.
            if "." not in pattern and leaf_key == pattern:
                matched = True
                break

        if matched:
            # FORMULA EVALUATION: VALUE TRANSFORMATION PIPELINE
            # Applies the registered formula (if callable) to normalize raw input signals before formatting.
            # [>] EXECUTING CUSTOM TRANSFORMATION
            if callable(formula):
                value = cast(float, formula(value))

            # NUMERIC PRECISION REFINEMENT: FLOAT STANDARDIZATION
            # Rounds floats to 3 decimal places to prevent excessive precision noise in the UI.
            # [>] EXECUTING ROUNDING LOGIC
            if isinstance(value, float):
                value = round(value, 3)

            # TRANSFORMATION PIPELINE: ATOMIC STRING CONSOLIDATION & COMPACT JOINING
            # Joins value and unit without a separator when compact is enabled, or with a single space
            # otherwise, stripping whitespace if unit is empty.
            # [+] APPLYING UNIT SUFFIX
            separator = "" if compact else " "
            return f"{value}{separator}{unit}".strip()

    # FALLBACK EXIT: NO MATCHING RULE
    # Returns raw signal if path/key does not require unit normalization, preventing unit leakage.
    return value
