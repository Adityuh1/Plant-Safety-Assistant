#!/usr/bin/env python3
"""Unit tests for the section-boundary chunker."""

import os
import sys
import json
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chunker import extract_metadata, chunk_document, find_section_boundaries

SAMPLE_SDS = """
# SAFETY DATA SHEET

**Document ID:** SDS-GACL-001
**Version:** 5.0
**Status:** ✅ CURRENT
**Revision Date:** 2025-06-15
**Superseded By:** None
**Clearance:** operator

---

## SECTION 1: IDENTIFICATION

| Field | Details |
|-------|---------|
| **Product Name** | Caustic Soda Lye |
| **Chemical Name** | Sodium Hydroxide Solution |
| **CAS Number** | 1310-73-2 |

---

## SECTION 2: HAZARD IDENTIFICATION

### GHS Classification
- **Skin Corrosion — Category 1A** (H314)
- **Serious Eye Damage — Category 1** (H318)

### Signal Word: DANGER

### Critical Plant-Specific Hazards
EXOTHERMIC DILUTION RISK: Adding water to concentrated NaOH causes
violent exothermic reaction. ALWAYS add NaOH to water, NEVER water to NaOH.

---

## SECTION 8: EXPOSURE CONTROLS / PERSONAL PROTECTION

### Occupational Exposure Limits
PEL (Ceiling): 2 mg/m3

### PPE
Chemical splash goggles, face shield, PVC/rubber gloves.
"""

SAMPLE_SOP_DEPRECATED = """
# STANDARD OPERATING PROCEDURE

**Document ID:** SOP-GACL-TANK-01
**Version:** 1.1
**Status:** ❌ DEPRECATED
**Superseded By:** SOP-GACL-TANK-02 v2.0
**Clearance:** operator

## TITLE: Confined Space Tank Entry Procedure

Old procedure content.

## 3. REQUIRED EQUIPMENT

Single O2 meter only.

## 4. PRE-ENTRY PROCEDURE

Basic atmospheric testing.
"""

class TestMetadataExtraction(unittest.TestCase):
    def test_sds_metadata(self):
        meta = extract_metadata(SAMPLE_SDS, "SDS-GACL-001.md")
        self.assertEqual(meta.doc_id, "SDS-GACL-001")
        self.assertEqual(meta.doc_type, "SDS")
        self.assertEqual(meta.version, "5.0")
        self.assertEqual(meta.status, "CURRENT")
        self.assertEqual(meta.clearance_role, "operator")
        self.assertIsNone(meta.superseded_by)

    def test_deprecated_sop_metadata(self):
        meta = extract_metadata(SAMPLE_SOP_DEPRECATED, "SOP-GACL-TANK-01.md")
        self.assertEqual(meta.doc_id, "SOP-GACL-TANK-01")
        self.assertEqual(meta.doc_type, "SOP")
        self.assertEqual(meta.status, "DEPRECATED")
        self.assertIsNotNone(meta.superseded_by)
        self.assertIn("SOP-GACL-TANK-02", meta.superseded_by)

class TestSectionBoundaryChunking(unittest.TestCase):
    def test_sds_sections_found(self):
        sections = find_section_boundaries(SAMPLE_SDS, "SDS")
        section_nums = [s[0] for s in sections]
        self.assertIn("1", section_nums)
        self.assertIn("2", section_nums)
        self.assertIn("8", section_nums)

    def test_hazard_statement_not_split(self):
        meta = extract_metadata(SAMPLE_SDS, "SDS-GACL-001.md")
        chunks = chunk_document(SAMPLE_SDS, meta)
        # Find the Section 2 chunk
        sec2_chunks = [c for c in chunks if c.section_number == "2"]
        self.assertTrue(len(sec2_chunks) > 0)
        # Verify the exothermic warning is complete in one chunk
        sec2_text = sec2_chunks[0].content
        if "EXOTHERMIC" in sec2_text:
            self.assertIn("NEVER water to NaOH", sec2_text)

    def test_chunk_ids_unique(self):
        meta = extract_metadata(SAMPLE_SDS, "SDS-GACL-001.md")
        chunks = chunk_document(SAMPLE_SDS, meta)
        ids = [c.chunk_id for c in chunks]
        self.assertEqual(len(ids), len(set(ids)), "Chunk IDs must be unique")

    def test_deprecated_status_propagated(self):
        meta = extract_metadata(SAMPLE_SOP_DEPRECATED, "SOP.md")
        chunks = chunk_document(SAMPLE_SOP_DEPRECATED, meta)
        for chunk in chunks:
            self.assertEqual(chunk.status, "DEPRECATED")

if __name__ == "__main__":
    unittest.main(verbosity=2)
