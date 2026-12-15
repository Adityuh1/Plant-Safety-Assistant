#!/usr/bin/env python3
"""
Task 4: Canonical Metadata Schema & Temporal Version Tagging

Validates chunks against the JSON schema and applies temporal version tags.
Demonstrates:
1. O(1) metadata-layer filtering for document freshness
2. Role-based clearance enforcement at retrieval time
3. Automatic DEPRECATED status detection and warning injection

Engineering Justification:
Filtering at the metadata layer is deterministic O(1) and avoids relying on
LLM attention or token generation to enforce document freshness and role clearances.
"""

import os
import json
from typing import Optional

# ─────────────────────────────────────────────────────────────
# Schema Validation (lightweight, no jsonschema dependency required)
# ─────────────────────────────────────────────────────────────

REQUIRED_FIELDS = [
    "chunk_id", "doc_id", "doc_type", "section_title",
    "version", "status", "clearance_role", "content",
    "content_hash", "created_at"
]

VALID_STATUSES = {"CURRENT", "DEPRECATED"}
VALID_DOC_TYPES = {"SDS", "SOP"}
VALID_ROLES = {"visitor", "operator", "ehs_specialist"}

# Role hierarchy: higher roles can access lower-clearance documents
ROLE_HIERARCHY = {
    "visitor": 0,
    "operator": 1,
    "ehs_specialist": 2
}

def validate_chunk(chunk: dict) -> tuple[bool, list[str]]:
    """
    Validate a chunk against the metadata schema.
    Returns (is_valid, list_of_errors).
    """
    errors = []

    # Check required fields
    for field in REQUIRED_FIELDS:
        if field not in chunk:
            errors.append(f"Missing required field: {field}")

    # Validate field values
    if chunk.get("status") not in VALID_STATUSES:
        errors.append(f"Invalid status: {chunk.get('status')}. Must be one of {VALID_STATUSES}")

    if chunk.get("doc_type") not in VALID_DOC_TYPES:
        errors.append(f"Invalid doc_type: {chunk.get('doc_type')}. Must be one of {VALID_DOC_TYPES}")

    if chunk.get("clearance_role") not in VALID_ROLES:
        errors.append(f"Invalid clearance_role: {chunk.get('clearance_role')}. Must be one of {VALID_ROLES}")

    # Validate content length
    if len(chunk.get("content", "")) < 50:
        errors.append(f"Content too short: {len(chunk.get('content', ''))} chars (minimum 50)")

    # Validate DEPRECATED chunks have superseded_by
    if chunk.get("status") == "DEPRECATED" and not chunk.get("superseded_by"):
        errors.append("DEPRECATED chunks must have a superseded_by reference")

    return len(errors) == 0, errors

# ─────────────────────────────────────────────────────────────
# Pre-Retrieval Filters
# ─────────────────────────────────────────────────────────────

def filter_by_role(chunks: list[dict], user_role: str) -> list[dict]:
    """
    Pre-retrieval role-based filtering.
    Drops chunks requiring higher clearance than the user has.
    This is O(n) but runs BEFORE vector search, preventing
    unauthorized documents from ever entering the context window.
    """
    user_level = ROLE_HIERARCHY.get(user_role, 0)
    return [
        chunk for chunk in chunks
        if ROLE_HIERARCHY.get(chunk.get("clearance_role", "operator"), 0) <= user_level
    ]

def filter_by_status(chunks: list[dict], include_deprecated: bool = True) -> list[dict]:
    """
    Filter chunks by document status.
    If include_deprecated=True, deprecated chunks are included but flagged.
    If include_deprecated=False, deprecated chunks are excluded entirely.
    """
    if include_deprecated:
        return chunks
    return [c for c in chunks if c.get("status") != "DEPRECATED"]

# ─────────────────────────────────────────────────────────────
# Outdated Version Warning Injection
# ─────────────────────────────────────────────────────────────

def check_deprecated_warnings(chunks: list[dict]) -> list[dict]:
    """
    Inspect retrieved chunks for DEPRECATED status.
    Injects warning banners into deprecated chunks.
    """
    processed = []
    for chunk in chunks:
        if chunk.get("status") == "DEPRECATED":
            warning = (
                f"\n\n⚠️ OUTDATED PROTOCOL WARNING ⚠️\n"
                f"This document ({chunk.get('doc_id')}, Version {chunk.get('version')}) "
                f"has been DEPRECATED.\n"
                f"Superseded by: {chunk.get('superseded_by', 'Unknown')}\n"
                f"DO NOT follow this procedure for active operations.\n"
                f"Contact EHS Department: +91-265-2232861\n"
            )
            chunk = chunk.copy()
            chunk["_deprecated_warning"] = warning
            chunk["_is_outdated"] = True
        else:
            chunk = chunk.copy()
            chunk["_is_outdated"] = False

        processed.append(chunk)
    return processed

# ─────────────────────────────────────────────────────────────
# Main Pipeline
# ─────────────────────────────────────────────────────────────

def process_and_validate(chunks_path: str, user_role: str = "operator"):
    """Full metadata validation and tagging pipeline."""
    # Load chunks
    with open(chunks_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    print(f"\n📊 Loaded {len(chunks)} chunks from {chunks_path}")

    # Step 1: Validate all chunks
    print("\n🔍 Step 1: Schema Validation")
    valid_count = 0
    invalid_count = 0
    for chunk in chunks:
        is_valid, errors = validate_chunk(chunk)
        if is_valid:
            valid_count += 1
        else:
            invalid_count += 1
            print(f"  ❌ {chunk.get('chunk_id', 'UNKNOWN')}: {errors}")
    print(f"  ✅ Valid: {valid_count} | ❌ Invalid: {invalid_count}")

    # Step 2: Role-based filtering
    print(f"\n🔐 Step 2: Role-Based Pre-Retrieval Filtering (role={user_role})")
    filtered = filter_by_role(chunks, user_role)
    dropped = len(chunks) - len(filtered)
    print(f"  Accessible: {len(filtered)} | Restricted: {dropped}")
    if dropped > 0:
        restricted_docs = set(
            c.get("doc_id") for c in chunks
            if ROLE_HIERARCHY.get(c.get("clearance_role", "operator"), 0)
               > ROLE_HIERARCHY.get(user_role, 0)
        )
        for doc in restricted_docs:
            print(f"  🔒 {doc} — requires higher clearance")

    # Step 3: Deprecated warning injection
    print(f"\n⚠️  Step 3: Outdated Version Detection")
    processed = check_deprecated_warnings(filtered)
    deprecated = [c for c in processed if c.get("_is_outdated")]
    if deprecated:
        for chunk in deprecated:
            print(f"  ⚠️  {chunk['doc_id']} (v{chunk['version']})")
            print(f"     Superseded by: {chunk.get('superseded_by', 'Unknown')}")
    else:
        print(f"  ✅ No deprecated documents in filtered set")

    # Summary
    print(f"\n{'=' * 55}")
    print(f"  METADATA TAGGING SUMMARY")
    print(f"{'=' * 55}")
    print(f"  Total chunks:         {len(chunks)}")
    print(f"  Valid chunks:         {valid_count}")
    print(f"  Accessible (role={user_role}): {len(filtered)}")
    print(f"  Deprecated (warned):  {len(deprecated)}")
    print(f"  Ready for embedding:  {len(filtered) - len(deprecated)} (clean) + {len(deprecated)} (with warnings)")
    print(f"{'=' * 55}")

if __name__ == "__main__":
    import sys
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    chunks_path = os.path.join(project_dir, "pipeline", "chunk_output", "all_chunks.json")

    # Default to operator role, can pass as argument
    user_role = sys.argv[1] if len(sys.argv) > 1 else "operator"

    if not os.path.exists(chunks_path):
        print("❌ Chunks not found. Run the chunking pipeline first:")
        print("   python pipeline/chunker.py")
        sys.exit(1)

    process_and_validate(chunks_path, user_role)

    # Demo: Show different role access
    print("\n" + "=" * 55)
    print("  ROLE ACCESS COMPARISON DEMO")
    print("=" * 55)
    for role in ["visitor", "operator", "ehs_specialist"]:
        with open(chunks_path, "r", encoding="utf-8") as f:
            all_chunks = json.load(f)
        filtered = filter_by_role(all_chunks, role)
        print(f"  {role:<20} → {len(filtered)}/{len(all_chunks)} chunks accessible")
