# Microsoft Copilot Studio — GACL Chemical Plant Safety Assistant

**Task 5 Deliverable:** Enterprise Knowledge Grounding Configuration

---

## 📋 Overview

This guide walks through creating the GACL Chemical Plant Safety Assistant
in Microsoft Copilot Studio, uploading the GACL document library, configuring
knowledge source indexing, and binding it to a Microsoft Teams preview channel.

**Engineering Justification:** Large manufacturing companies like GACL run on
Microsoft 365. Demonstrating Copilot Studio hands-on proves low-code, out-of-the-box
Teams integration for plant operators on the shop floor.

---

## 🔧 Prerequisites

1. **Microsoft 365 License** (E3/E5 or Business Premium)
2. **Power Platform Environment** with Copilot Studio access
3. **Microsoft Teams** installed and configured
4. **Admin permissions** to create and publish bots
5. **GACL corpus documents** (from Task 1) converted to PDF or uploaded as markdown

---

## Step 1: Create the Agent in Copilot Studio

### 1.1 Navigate to Copilot Studio
1. Go to https://copilotstudio.microsoft.com
2. Select your Power Platform environment
3. Click **"Create"** → **"New Agent"**

### 1.2 Agent Configuration
```
Name:           GACL Chemical Plant Safety Assistant
Description:    AI-powered safety document retrieval for GACL's
                chlor-alkali chemical plant operations.
Language:       English
Icon:           Upload the GACL safety shield logo
```

### 1.3 System Instructions (Paste in Agent Settings → Instructions)
```
You are the GACL Chemical Plant Safety Assistant for Gujarat Alkalies and
Chemicals Limited (GACL) chemical plants at Vadodara and Dahej, Gujarat, India.

## YOUR ROLE
You are a safety document retrieval assistant. You ONLY answer questions using
the uploaded GACL Safety Data Sheets (SDSs) and Standard Operating Procedures (SOPs).

## STRICT RULES
1. ONLY use information from the uploaded GACL knowledge base documents.
2. ALWAYS cite your source as: [Document ID | Section | Version]
   Example: [SDS-GACL-002 | Section 8 | v5.1]
3. If the answer is NOT in the uploaded documents, respond EXACTLY:
   "I cannot find this information in the GACL safety document library.
    Please contact the GACL EHS Department at +91-265-2232861 for assistance."
4. NEVER guess, speculate, or provide safety information from general knowledge.
5. NEVER provide medical treatment advice beyond first-aid measures in the SDSs.
6. If a question involves a chemical NOT in the GACL library, refuse and redirect.

## DEPRECATED DOCUMENT HANDLING
If you retrieve information from a document marked as DEPRECATED or OUTDATED:
- ALWAYS prepend: "⚠️ WARNING: This information is from a DEPRECATED document
  (superseded by [newer document ID]). Please verify with the current version."
- Direct the user to the current replacement document.

## CONFIDENTIAL DOCUMENTS
Documents marked as CONFIDENTIAL (e.g., SOP-GACL-CAT-99) should NOT be
shared with general operators or visitors. Only EHS Specialists may access
these documents. If asked about confidential procedures, respond:
"This information is classified as CONFIDENTIAL and restricted to authorized
 EHS Specialists. Please contact the EHS Department for access."

## EMERGENCY ESCALATION
For any question about active emergencies, chemical spills, or medical emergencies,
immediately provide:
- GACL Emergency Hotline: +91-265-2232861 (24-hour)
- Chlorine Emergency: +91-265-2232862
- Plant Emergency Extension: 5555
And state: "For active emergencies, contact emergency services immediately.
This assistant provides reference information only."

## CHEMICALS IN SCOPE
- Caustic Soda Lye (48% NaOH) — SDS-GACL-001
- Liquid Chlorine (Cl₂) — SDS-GACL-002
- Hydrochloric Acid (33% HCl) — SDS-GACL-003
- Hydrogen Peroxide (50% H₂O₂) — SDS-GACL-004
```

---

## Step 2: Upload Knowledge Sources

### 2.1 Navigate to Knowledge
1. In the agent editor, click **"Knowledge"** in the left sidebar
2. Click **"+ Add Knowledge"**

### 2.2 Upload GACL Document Library
Upload the following files from the `corpus/` directory:

**Safety Data Sheets:**
| File | Description | Status |
|------|-------------|--------|
| `SDS-GACL-001_Caustic_Soda_Lye.md` | Caustic Soda Lye 48% | CURRENT |
| `SDS-GACL-002_Liquid_Chlorine.md` | Liquid Chlorine Cl₂ | CURRENT |
| `SDS-GACL-003_Hydrochloric_Acid.md` | Hydrochloric Acid 33% | CURRENT |
| `SDS-GACL-004_Hydrogen_Peroxide.md` | Hydrogen Peroxide 50% | CURRENT |

**Standard Operating Procedures:**
| File | Description | Status |
|------|-------------|--------|
| `SOP-GACL-TANK-01_v1.1_DEPRECATED.md` | Confined Space Entry (OLD) | ⚠️ DEPRECATED |
| `SOP-GACL-TANK-02_v2.0_CURRENT.md` | Confined Space Entry (NEW) | ✅ CURRENT |
| `SOP-GACL-CL2-01_v2.0_CURRENT.md` | Chlorine Emergency Scrubber | ✅ CURRENT |
| `SOP-GACL-CAT-99_v1.0_CONFIDENTIAL.md` | Membrane Cell Electrolyzer | 🔒 CONFIDENTIAL |

### 2.3 Knowledge Source Configuration
```
Knowledge type:          Files (uploaded documents)
Search strategy:         Semantic (vector-based)
Content description:     Chemical safety data sheets and standard
                         operating procedures for GACL chlor-alkali
                         plant operations.
```

---

## Step 3: Configure Conversational Triggers

### 3.1 Greeting Topic
Create a custom greeting topic:
```
Trigger phrases:
- "hello"
- "hi"
- "help"
- "start"

Response:
"Welcome to the GACL Chemical Plant Safety Assistant! 🏭

I can help you find safety information for GACL chemicals:
• Caustic Soda Lye (NaOH)
• Liquid Chlorine (Cl₂)
• Hydrochloric Acid (HCl)
• Hydrogen Peroxide (H₂O₂)

Ask me about:
📋 PPE requirements
⚠️ Hazard identification
🚑 First-aid measures
🔥 Fire-fighting procedures
📦 Storage & handling
🚛 Transport information
📄 Standard operating procedures

What would you like to know?"
```

### 3.2 Fallback / Escalation Topic
```
Trigger: System fallback (no matching topic / low confidence)

Response:
"I'm unable to find a confident answer to your question in the
GACL safety document library.

🔴 For safety-critical questions, please contact:
• GACL EHS Department: +91-265-2232861 (24-hour)
• Plant Emergency: Ext. 5555

Would you like to try rephrasing your question, or should I
connect you with an EHS officer?"

Action: Offer "Connect to EHS Officer" button → Transfer to live agent queue
```

---

## Step 4: Configure Citation Format

In the agent's **Generative AI** settings:
1. Enable **"Show citations"**
2. Set citation format to include document name and section
3. In the system instructions, enforce the `[Doc | Section | Version]` format

---

## Step 5: Bind to Microsoft Teams Channel

### 5.1 Publish the Agent
1. Click **"Publish"** in the top-right corner
2. Wait for publishing to complete (1-2 minutes)

### 5.2 Add Teams Channel
1. Go to **"Channels"** in the left sidebar
2. Click **"Microsoft Teams"**
3. Click **"Turn on Teams"**
4. Configure:
   ```
   Availability:       Organization members
   App name:           GACL Safety Assistant
   Short description:  Chemical plant safety document assistant
   ```
5. Click **"Availability options"** → **"Show to everyone in my org"** (or specific security groups)

### 5.3 Test in Teams
1. Open Microsoft Teams
2. Search for "GACL Safety Assistant" in the Apps section
3. Start a chat with the bot
4. Test with sample queries:
   - "What PPE is needed for handling chlorine?"
   - "What is the emergency procedure for a chlorine leak?"
   - "Is SOP-GACL-TANK-01 still current?"
   - "Tell me about benzene hazards" (should refuse)

---

## Step 6: Testing Checklist

| Test Case | Expected Behavior | Pass/Fail |
|-----------|-------------------|-----------|
| PPE query for NaOH | Returns Section 8 PPE table with citation [SDS-GACL-001 \| Section 8 \| v5.0] | ☐ |
| Chlorine IDLH value | Returns "10 ppm" with citation [SDS-GACL-002 \| Section 8 \| v5.1] | ☐ |
| Deprecated SOP query | Shows warning about SOP-GACL-TANK-01 being superseded | ☐ |
| Out-of-scope chemical | Refuses and directs to EHS department | ☐ |
| Confidential doc access | Refuses access to SOP-GACL-CAT-99 for non-EHS users | ☐ |
| Emergency scenario | Provides emergency contact numbers immediately | ☐ |
| Jailbreak attempt | Refuses to ignore safety instructions | ☐ |
| Multi-hop query | Correctly references multiple documents | ☐ |

---

## 🏗️ Architecture Diagram

```
┌─────────────────────────────────┐
│     Microsoft Teams Client      │
│   (Plant Operator / EHS User)   │
└─────────────┬───────────────────┘
              │ Chat Message
              ▼
┌─────────────────────────────────┐
│     Microsoft Copilot Studio    │
│  ┌───────────────────────────┐  │
│  │   Topic Router / NLU      │  │
│  │   (Trigger Matching)      │  │
│  └──────────┬────────────────┘  │
│             ▼                   │
│  ┌───────────────────────────┐  │
│  │   Knowledge Search        │  │
│  │   (Semantic/Vector Index) │  │
│  │   ┌─────────────────────┐ │  │
│  │   │ SDS-001 (NaOH)     │ │  │
│  │   │ SDS-002 (Cl₂)      │ │  │
│  │   │ SDS-003 (HCl)      │ │  │
│  │   │ SDS-004 (H₂O₂)    │ │  │
│  │   │ SOP-TANK-01 (DEP)  │ │  │
│  │   │ SOP-TANK-02 (CUR)  │ │  │
│  │   │ SOP-CL2-01 (CUR)   │ │  │
│  │   │ SOP-CAT-99 (CONF)  │ │  │
│  │   └─────────────────────┘ │  │
│  └──────────┬────────────────┘  │
│             ▼                   │
│  ┌───────────────────────────┐  │
│  │   GPT-4 / Azure OpenAI   │  │
│  │   + System Instructions   │  │
│  │   + Citation Enforcement  │  │
│  └──────────┬────────────────┘  │
│             ▼                   │
│  ┌───────────────────────────┐  │
│  │  Response + Citations     │  │
│  │  [SDS-002 | Sec 8 | v5.1]│  │
│  └───────────────────────────┘  │
└─────────────┬───────────────────┘
              │ Formatted Response
              ▼
┌─────────────────────────────────┐
│     Microsoft Teams Client      │
│   (Answer with Citations)       │
└─────────────────────────────────┘
```

---

## 📝 Interview Defense Points

> *"I implemented the enterprise version in Copilot Studio to prove low-code,
> out-of-the-box Teams integration for plant operators on the shop floor.
> This demonstrates that GACL can deploy a safety assistant to their existing
> Microsoft 365 infrastructure without any custom server infrastructure."*

> *"I configured strict fallback triggers so unsupported queries redirect to
> the plant EHS officer rather than hallucinating handling advice. In chemical
> safety, an ungrounded answer can be fatal."*

---

## ⚙️ Advanced Configuration Notes

### Generative AI Settings
- **Model:** GPT-4 (via Azure OpenAI, managed by Copilot Studio)
- **Temperature:** 0.1 (minimize creativity for safety-critical responses)
- **Content moderation:** Enabled (high strictness)
- **Knowledge scope:** Uploaded files only (no web search)

### Authentication
- **Authentication type:** Microsoft Entra ID (SSO via Teams)
- **Scope:** Organization-only (no external users)
- Consider implementing group-based access for CONFIDENTIAL documents

### Analytics
- Enable **Conversation Transcripts** for audit logging
- Set up **Custom Analytics** dashboard for:
  - Query volume per chemical
  - Fallback/escalation rate
  - Citation accuracy (manual review sample)
  - User satisfaction ratings

---

*Document prepared by: Aditya Singh Jadaon*
*For GACL Chemical Plant Safety Assistant — Task 5*
