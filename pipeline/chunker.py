#!/usr/bin/env python3
"""
Task 3: Semantic & Section-Boundary Chunking Pipeline

Chunks GACL Safety Data Sheets and SOPs by chemical hazard sections
rather than naive character/token sliding windows.

Key Design Principles:
1. NEVER split hazard statements mid-sentence
2. Preserve complete regulatory safety units (GHS sections)
3. Maintain document-level metadata for each chunk
4. Handle both SDS (16-section) and SOP formats

Engineering Justification:
Fixed-size chunking (e.g., 500 characters) can cut off mid-sentence
across hazard statements (e.g., separating "Do not add water" from
"causes explosive boiling"). Section-aware chunking preserves
deterministic semantic safety units.
"""

import os
import re
import json
import hashlib
from dataclasses import dataclass, asdict
from typing import Optional
from datetime import datetime

# ─────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────

# SDS sections per GHS format
SDS_SECTIONS = [
    "SECTION 1",  "SECTION 2",  "SECTION 3",  "SECTION 4",
    "SECTION 5",  "SECTION 6",  "SECTION 7",  "SECTION 8",
    "SECTION 9",  "SECTION 10", "SECTION 11", "SECTION 12",
    "SECTION 13", "SECTION 14", "SECTION 15", "SECTION 16",
]

# SOP sections (numbered headers)
SOP_SECTION_PATTERN = re.compile(
    r"^##\s+(\d+\.\s+.+|SECTION\s+\d+|TITLE:.+|KEY CHANGES.+)",
    re.MULTILINE
)

# Metadata extraction patterns
DOC_ID_PATTERN = re.compile(r"\*\*Document ID:\*\*\s*(.+)")
VERSION_PATTERN = re.compile(r"\*\*Version:\*\*\s*(.+)")
STATUS_PATTERN = re.compile(r"\*\*Status:\*\*\s*(?:✅|❌|⛔)?\s*(.+)")
SUPERSEDED_PATTERN = re.compile(r"\*\*Superseded By:\*\*\s*(.+)")
CLEARANCE_PATTERN = re.compile(r"\*\*Clearance:\*\*\s*(?:⛔)?\s*(.+)")
CHEMICAL_PATTERN = re.compile(r"\*\*(?:Product Name|Chemical Name)\*\*\s*\|\s*(.+)")

# Maximum chunk size (characters) — safety net for very long sections
MAX_CHUNK_SIZE = 4000

# ─────────────────────────────────────────────────────────────
# Data Classes
# ─────────────────────────────────────────────────────────────

@dataclass
class DocumentMetadata:
    """Metadata extracted from document headers."""
    doc_id: str
    doc_type: str           # "SDS" or "SOP"
    chemical: Optional[str]
    version: str
    status: str             # "CURRENT", "DEPRECATED", "CONFIDENTIAL"
    superseded_by: Optional[str]
    clearance_role: str     # "operator", "ehs_specialist", "visitor"
    source_file: str

@dataclass
class Chunk:
    """A single semantic chunk with metadata."""
    chunk_id: str
    doc_id: str
    doc_type: str
    chemical: Optional[str]
    section_title: str
    section_number: Optional[str]
    content: str
    version: str
    status: str
    superseded_by: Optional[str]
    clearance_role: str
    source_file: str
    chunk_index: int
    total_chunks: int
    char_count: int
    content_hash: str
    created_at: str

# ─────────────────────────────────────────────────────────────
# Metadata Extraction
# ─────────────────────────────────────────────────────────────

def extract_metadata(content: str, filename: str) -> DocumentMetadata:
    """Extract document-level metadata from the header block."""

    def find_match(pattern, text, default="Unknown"):
        match = pattern.search(text)
        return match.group(1).strip() if match else default

    # Extract header block (first 1000 chars usually contain all metadata)
    header = content[:1500]

    doc_id = find_match(DOC_ID_PATTERN, header, "UNKNOWN")
    version = find_match(VERSION_PATTERN, header, "0.0")
    status_raw = find_match(STATUS_PATTERN, header, "CURRENT").upper()
    superseded_by_raw = find_match(SUPERSEDED_PATTERN, header, "None")
    clearance_raw = find_match(CLEARANCE_PATTERN, header, "operator").lower()

    # Determine status
    if "DEPRECATED" in status_raw:
        status = "DEPRECATED"
    elif "CONFIDENTIAL" in content[:500]:
        status = "CURRENT"  # still current, just restricted
    else:
        status = "CURRENT"

    # Determine document type
    doc_type = "SDS" if "SDS" in doc_id else "SOP"

    # Extract chemical name
    chemical_match = CHEMICAL_PATTERN.search(content)
    chemical = chemical_match.group(1).strip() if chemical_match else None

    # Handle superseded_by
    superseded_by = None if superseded_by_raw in ("None", "null", "N/A") else superseded_by_raw

    # Determine clearance
    if "ehs_specialist" in clearance_raw:
        clearance_role = "ehs_specialist"
    elif "CONFIDENTIAL" in content[:500]:
        clearance_role = "ehs_specialist"
    else:
        clearance_role = "operator"

    return DocumentMetadata(
        doc_id=doc_id,
        doc_type=doc_type,
        chemical=chemical,
        version=version,
        status=status,
        superseded_by=superseded_by,
        clearance_role=clearance_role,
        source_file=filename
    )

# ─────────────────────────────────────────────────────────────
# Section-Boundary Chunking
# ─────────────────────────────────────────────────────────────

def find_section_boundaries(content: str, doc_type: str) -> list[tuple[str, str, int, int]]:
    """
    Find section boundaries in the document.
    Returns list of (section_number, section_title, start_pos, end_pos).
    """
    sections = []

    if doc_type == "SDS":
        # SDS uses "## SECTION N:" pattern
        pattern = re.compile(
            r"^##\s+(SECTION\s+(\d+):\s*(.+?)$)",
            re.MULTILINE
        )
        matches = list(pattern.finditer(content))

        for i, match in enumerate(matches):
            section_num = match.group(2)
            section_title = match.group(3).strip()
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
            sections.append((section_num, section_title, start, end))

    else:
        # SOP uses "## N." or "## TITLE:" pattern
        pattern = re.compile(
            r"^##\s+(?:(\d+)\.\s+(.+?)|(TITLE):\s*(.+?)|(KEY CHANGES.+?))$",
            re.MULTILINE
        )
        matches = list(pattern.finditer(content))

        for i, match in enumerate(matches):
            if match.group(1):
                section_num = match.group(1)
                section_title = match.group(2).strip()
            elif match.group(3):
                section_num = "0"
                section_title = match.group(4).strip() if match.group(4) else "Title"
            elif match.group(5):
                section_num = "CHANGES"
                section_title = match.group(5).strip()
            else:
                continue

            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
            sections.append((section_num, section_title, start, end))

    # If no sections found, treat entire document as one chunk
    if not sections:
        sections.append(("0", "Full Document", 0, len(content)))

    return sections

def split_large_section(content: str, max_size: int = MAX_CHUNK_SIZE) -> list[str]:
    """
    Split an oversized section into sub-chunks at paragraph boundaries.
    NEVER splits mid-sentence — uses paragraph breaks (double newline).
    """
    if len(content) <= max_size:
        return [content]

    chunks = []
    current = ""
    paragraphs = content.split("\n\n")

    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_size:
            current += ("\n\n" if current else "") + para
        else:
            if current:
                chunks.append(current.strip())
            current = para

    if current.strip():
        chunks.append(current.strip())

    return chunks if chunks else [content]

def chunk_document(content: str, metadata: DocumentMetadata) -> list[Chunk]:
    """
    Chunk a document by section boundaries.
    Preserves complete hazard sections as atomic safety units.
    """
    sections = find_section_boundaries(content, metadata.doc_type)
    chunks = []
    chunk_index = 0

    for section_num, section_title, start, end in sections:
        section_content = content[start:end].strip()

        # Skip very short sections (headers only)
        if len(section_content) < 50:
            continue

        # Split if section exceeds max size
        sub_chunks = split_large_section(section_content)

        for i, sub_content in enumerate(sub_chunks):
            # Generate chunk ID
            sec_id = f"SEC{section_num.zfill(2)}" if section_num.isdigit() else f"SEC-{section_num}"
            suffix = f"-P{i+1}" if len(sub_chunks) > 1 else ""
            chunk_id = f"GACL-{metadata.doc_id}-{sec_id}{suffix}"

            # Content hash for deduplication
            content_hash = hashlib.sha256(sub_content.encode()).hexdigest()[:16]

            chunk = Chunk(
                chunk_id=chunk_id,
                doc_id=metadata.doc_id,
                doc_type=metadata.doc_type,
                chemical=metadata.chemical,
                section_title=section_title,
                section_number=section_num,
                content=sub_content,
                version=metadata.version,
                status=metadata.status,
                superseded_by=metadata.superseded_by,
                clearance_role=metadata.clearance_role,
                source_file=metadata.source_file,
                chunk_index=chunk_index,
                total_chunks=0,  # Updated after all chunks created
                char_count=len(sub_content),
                content_hash=content_hash,
                created_at=datetime.now().isoformat()
            )
            chunks.append(chunk)
            chunk_index += 1

    # Update total_chunks count
    for chunk in chunks:
        chunk.total_chunks = len(chunks)

    return chunks

# ─────────────────────────────────────────────────────────────
# Pipeline Runner
# ─────────────────────────────────────────────────────────────

def process_corpus(corpus_dir: str, output_dir: str) -> dict:
    """
    Process all documents in the corpus directory.
    Returns processing statistics.
    """
    os.makedirs(output_dir, exist_ok=True)
    all_chunks = []
    stats = {
        "total_documents": 0,
        "total_chunks": 0,
        "sds_documents": 0,
        "sop_documents": 0,
        "deprecated_documents": 0,
        "confidential_documents": 0,
        "chunks_per_document": {}
    }

    # Process SDS files
    sds_dir = os.path.join(corpus_dir, "sds")
    if os.path.exists(sds_dir):
        for filename in sorted(os.listdir(sds_dir)):
            if filename.endswith(".md"):
                filepath = os.path.join(sds_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                metadata = extract_metadata(content, filename)
                chunks = chunk_document(content, metadata)

                stats["total_documents"] += 1
                stats["sds_documents"] += 1
                stats["total_chunks"] += len(chunks)
                stats["chunks_per_document"][metadata.doc_id] = len(chunks)

                all_chunks.extend(chunks)
                print(f"  📄 {filename}: {len(chunks)} chunks")

    # Process SOP files
    sop_dir = os.path.join(corpus_dir, "sops")
    if os.path.exists(sop_dir):
        for filename in sorted(os.listdir(sop_dir)):
            if filename.endswith(".md"):
                filepath = os.path.join(sop_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                metadata = extract_metadata(content, filename)
                chunks = chunk_document(content, metadata)

                if metadata.status == "DEPRECATED":
                    stats["deprecated_documents"] += 1
                if metadata.clearance_role == "ehs_specialist":
                    stats["confidential_documents"] += 1

                stats["total_documents"] += 1
                stats["sop_documents"] += 1
                stats["total_chunks"] += len(chunks)
                stats["chunks_per_document"][metadata.doc_id] = len(chunks)

                all_chunks.extend(chunks)
                print(f"  📄 {filename}: {len(chunks)} chunks")

    # Write all chunks to output
    output_path = os.path.join(output_dir, "all_chunks.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump([asdict(c) for c in all_chunks], f, indent=2, ensure_ascii=False)
    print(f"\n  💾 Saved {len(all_chunks)} chunks to {output_path}")

    # Write individual chunk files for inspection
    for chunk in all_chunks:
        chunk_path = os.path.join(output_dir, f"{chunk.chunk_id}.json")
        with open(chunk_path, "w", encoding="utf-8") as f:
            json.dump(asdict(chunk), f, indent=2, ensure_ascii=False)

    return stats

def print_stats(stats: dict):
    """Print processing statistics."""
    print("\n" + "=" * 55)
    print("  CHUNKING PIPELINE STATISTICS")
    print("=" * 55)
    print(f"  Total Documents:     {stats['total_documents']}")
    print(f"    SDS Documents:     {stats['sds_documents']}")
    print(f"    SOP Documents:     {stats['sop_documents']}")
    print(f"    Deprecated:        {stats['deprecated_documents']}")
    print(f"    Confidential:      {stats['confidential_documents']}")
    print(f"  Total Chunks:        {stats['total_chunks']}")
    print(f"\n  Chunks per Document:")
    for doc_id, count in stats['chunks_per_document'].items():
        print(f"    {doc_id}: {count} chunks")
    print("=" * 55)

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    corpus_dir = os.path.join(project_dir, "corpus")
    output_dir = os.path.join(script_dir, "chunk_output")

    print("🔧 GACL Section-Boundary Chunking Pipeline")
    print("-" * 45)
    stats = process_corpus(corpus_dir, output_dir)
    print_stats(stats)
