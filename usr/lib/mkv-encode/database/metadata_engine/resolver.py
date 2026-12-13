import re
from typing import Any, Iterable, cast


# DATA CONTAINER SUBSYSTEM: RECURSIVE VIRTUAL PATH RESOLUTION
# This utility resolves complex, multi-nested query paths with bracketed predicates (e.g., [id=123] or [language=chi|zho])
# into static virtual pointers, enabling dynamic filtering and duplicate-claim prevention during metadata synthesis.
# [>] EXECUTING VIRTUAL PATH RESOLUTION
def resolve_query_paths(
    sources: dict[str, Any], mapping_registry: dict[str, str]
) -> tuple[dict[str, Any], dict[str, str]]:
    """
    Resolves complex, multi-nested query paths into static pointers using iterative reduction
    and bracketed predicate matching, supporting pipe-delimited ('|') alternatives and
    preventing a single matched collection item from being claimed by multiple entries.

    Args:
        sources (dict[str, Any]): A dictionary of raw input data buffers.
        mapping_registry (dict[str, str]): The source-to-target mapping registry.

    Returns:
        tuple[dict[str, Any], dict[str, str]]: The augmented data pool with virtual injections
        and the sanitized registry.
    """
    # REGEX COMPILATION & PATTERN DEFINITION
    # Defines the pattern to capture upstream paths, target keys, predicates (including '|' alternatives), and remainders.
    bracket_pattern = r"(.*?)\.?([\w\d_-]+)\[([\w\d_-]+)=([\w\d_|-]+)\](.*)"

    # WORKSPACE INITIALIZATION & BUFFER CLONING
    # Initializes working copies of data sources and the output mapping registry, plus a set
    # of object IDs for items already claimed so later entries do not reuse the same item.
    resolved_sources = sources.copy()
    resolved_registry: dict[str, str] = {}
    claimed_item_ids: set[int] = set()
    matched_item_to_vid: dict[int, str] = {}
    slot_to_item: dict[tuple[str, str, str, str], dict[str, Any] | None] = {}
    slot_claimed_ids: dict[str, set[int]] = {}
    v_res_counter: int = 0

    # MAPPING REGISTRY ITERATION & PATH EVALUATION LOOP
    # Iterates through each source-to-target mapping entry to evaluate and resolve paths.
    for source_path, target_path in mapping_registry.items():
        current_working_path = source_path
        resolution_chain_broken = False
        entry_claimed_ids: set[int] = set()
        slot_prefix = (
            target_path.rsplit(".", 1)[0] if "." in target_path else target_path
        )
        current_slot_claims = slot_claimed_ids.setdefault(slot_prefix, set())

        # THE RESOLUTION LOOP: REWRITING PATHS FOR MULTI-DEPTH QUERIES
        # Continues resolving bracketed query predicates as long as they exist in the path.
        while "[" in current_working_path:
            match = re.search(bracket_pattern, current_working_path)

            # REGEX MATCH VALIDATION CHECK
            # Breaks the resolution chain if the path syntax fails to match the bracket pattern.
            if not match:
                resolution_chain_broken = True
                break

            prefix, list_key, q_key, q_val, remainder = match.groups()

            # BUFFER ACCESS: NAVIGATING THE HIERARCHY
            # Traverses the nested source dictionary structure based on the extracted prefix.
            search_area: Any = resolved_sources
            if prefix:
                for part in prefix.strip(".").split("."):
                    if part:
                        if isinstance(search_area, dict) and part in search_area:
                            search_area = cast(Any, search_area[part])
                        else:
                            resolution_chain_broken = True
                            break

                    if resolution_chain_broken:
                        break

            if resolution_chain_broken:
                break

            # ISOLATING TARGET COLLECTION
            # Verifies and isolates the target collection sequence or dictionary container.
            if isinstance(search_area, dict) and list_key in search_area:
                target_sequence = cast(Any, search_area[list_key])
            else:
                resolution_chain_broken = True
                break

            # PREDICATE MATCHING & NORMALIZATION
            # Normalizes allowed '|' predicate values and preserves the source collection's arrangement order.
            allowed_vals = {
                token.strip().lower()
                for token in str(q_val).split("|")
                if token.strip()
            }
            items_to_scan = cast(
                Iterable[Any],
                (
                    target_sequence.values()
                    if isinstance(target_sequence, dict)
                    else target_sequence
                ),
            )

            # ITERATIVE ITEM SCANNING & PREDICATE EVALUATION
            # Prefers 'eng' when listed in allowed_vals and present among unclaimed items; otherwise
            # selects the first unclaimed matching item in source arrangement order to avoid duplicates.
            slot_key = (slot_prefix, prefix, list_key, q_key)
            if slot_key in slot_to_item:
                cached_item = slot_to_item[slot_key]
                if cached_item is not None and (
                    id(cached_item) not in claimed_item_ids
                    or id(cached_item) in current_slot_claims
                ):
                    found_item = cached_item
                else:
                    found_item = None
            else:
                found_item = None
                first_source_match: dict[str, Any] | None = None
                for item in items_to_scan:
                    if isinstance(item, dict):
                        item_dict = cast(dict[str, Any], item)
                        if id(item_dict) in claimed_item_ids:
                            continue
                        raw_item_val = item_dict.get(q_key)
                        if raw_item_val is not None:
                            actual_val = str(raw_item_val).strip().lower()
                            if actual_val in allowed_vals:
                                if "eng" in allowed_vals and actual_val == "eng":
                                    found_item = item_dict
                                    break
                                if first_source_match is None:
                                    first_source_match = item_dict

                if found_item is None:
                    found_item = first_source_match

                slot_to_item[slot_key] = found_item

            if found_item:
                item_id = id(found_item)
                # VIRTUAL INJECTION: ROOT-LEVEL PINNING
                # Reuses an existing virtual pointer if this item was already injected, or pins a new one.
                if item_id in matched_item_to_vid:
                    v_id = matched_item_to_vid[item_id]
                else:
                    while f"v_res_{v_res_counter}" in resolved_sources:
                        v_res_counter += 1
                    v_id = f"v_res_{v_res_counter}"
                    v_res_counter += 1
                    resolved_sources[v_id] = found_item
                    matched_item_to_vid[item_id] = v_id

                entry_claimed_ids.add(item_id)

                # PATH RECONCILIATION & FRAGMENT RE-ASSEMBLY
                # Reconstructs the working path using the virtual root pointer and remainder.
                remainder = remainder.lstrip(".")
                current_working_path = f"{v_id}.{remainder}" if remainder else v_id
            else:
                resolution_chain_broken = True
                break

        # COMMIT CLAIMS ONLY WHEN RESOLUTION SUCCEEDS
        # Commits claimed items only after the full bracket chain for this entry succeeds,
        # and registers the resolved virtual path or fallback source path.
        if not resolution_chain_broken:
            current_slot_claims.update(entry_claimed_ids)
            claimed_item_ids.update(entry_claimed_ids)
            resolved_registry[current_working_path] = target_path
        else:
            resolved_registry[source_path] = target_path

    # RESOLUTION MANIFEST RETURN
    # Returns the augmented data sources dictionary and the updated mapping registry.
    return resolved_sources, resolved_registry
