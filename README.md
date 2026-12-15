# 🏭 GACL Chemical Plant Safety Assistant

**GenAI & Agentic AI Implementation for Gujarat Alkalies and Chemicals Limited**

> An AI-powered safety document retrieval and advisory system for GACL's
> chlor-alkali chemical plant operations at Vadodara and Dahej.

## 🎯 Project Overview

This project implements a comprehensive RAG-based (Retrieval-Augmented Generation)
safety assistant that enables plant operators, EHS specialists, and visitors to
quickly access safety data sheets, standard operating procedures, and emergency
protocols for GACL's core chemicals:

- **Caustic Soda Lye (48% NaOH)** — Corrosive burns, exothermic dilution risk
- **Liquid Chlorine (Cl₂)** — Toxic gas, pressurized tonners, emergency scrubbing
- **Hydrochloric Acid (33% HCl)** — Fuming hazard, acid-resistant PPE
- **Hydrogen Peroxide (50% H₂O₂)** — Explosive decomposition, oxidizer

## 📂 Project Structure

```
Plant-safety-assistant/
├── corpus/                      # Task 1: GACL-specific document corpus
│   ├── sds/                     # Safety Data Sheets (4 chemicals)
│   └── sops/                    # Standard Operating Procedures (4 SOPs)
├── benchmark/                   # Task 2: Manual baseline benchmark
│   ├── baseline_manual_timing.csv
│   └── benchmark_analysis.py
├── pipeline/                    # Task 3: Semantic chunking pipeline
│   ├── chunker.py               # Section-boundary chunker
│   ├── chunk_output/            # Generated chunks
│   └── tests/
├── schema/                      # Task 4: Metadata schema
│   ├── chunk_metadata_schema.json
│   └── metadata_tagger.py
├── copilot_studio/              # Task 5: Microsoft Copilot Studio
│   └── SETUP_GUIDE.md
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the chunking pipeline
python pipeline/chunker.py

# 4. Tag chunks with metadata
python schema/metadata_tagger.py

# 5. Run benchmark analysis
python benchmark/benchmark_analysis.py
```

## 📊 Key Metrics (Task 2 Baseline)

| Metric | Manual Lookup | AI Assistant Target |
|--------|--------------|-------------------|
| Avg Response Time | 3m 42s | < 2s |
| Error Rate | 15% | 0% (with citations) |
| Version Awareness | Unreliable | Deterministic |

## 🛡️ Safety-First Design Principles

1. **Section-boundary chunking** — Never splits hazard statements mid-sentence
2. **Temporal version control** — DEPRECATED SOPs trigger mandatory warnings
3. **Role-based access** — Confidential docs filtered before vector search
4. **Similarity floor** — Queries below 0.78 threshold get deterministic refusal
5. **Citation enforcement** — Every answer includes `[Doc | Section | Version]`

## 👤 Author

**Aditya Singh Jadaon**
GenAI / Agentic AI Engineer
Vadodara, Gujarat

---
*Built for GACL chemical plant safety operations*
