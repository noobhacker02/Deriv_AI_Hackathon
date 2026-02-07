![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white) ![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white) ![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white) ![TailwindCSS](https://img.shields.io/badge/tailwindcss-%2338B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white) ![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
---

# 🛡️ Deriv Regulatory Radar v3.1

### AI-Powered DFSA Compliance & Auto-Remediation System

> **"From 3 weeks of legal review to 30 seconds of AI automation."**

---

## 🎥 Live Demo
<img width="1010" height="908" alt="image" src="https://github.com/user-attachments/assets/90248b7e-351d-4c9a-b6c1-80a513c7bf6e" />

*(Click the image below to watch the system in action)*

---

## ⚡ The Problem vs. The Solution

| The Old Way (Manual) | 🛡️ The Deriv Radar Way (AI) |
| --- | --- |
| ❌ **Slow:** Legal review takes 5-15 days. | ✅ **Instant:** Full audit in < 5 seconds. |
| ❌ **Static:** Rules are stuck in PDFs/emails. | ✅ **Dynamic:** Ingests PDFs & learns rules instantly. |
| ❌ **Binary:** Just says "Rejected". | ✅ **Generative:** Auto-rewrites ads to be compliant. |
| ❌ **Costly:** High operational & legal fees. | ✅ **Scalable:** $0 marginal cost per check. |

---

## 🧪 Test Scenarios & Expected Results

We have calibrated the system with 3 specific test cases to demonstrate accuracy, edge-case handling, and false-positive prevention.

### 1️⃣ The "High Risk" Ad (FAIL)

<img width="800" height="600" alt="test_ad_HIGH_RISK" src="https://github.com/user-attachments/assets/d0b3a06d-a248-4304-aa3b-d3205126070c" />


*An aggressive marketing asset promising the impossible.*

* **Input:** `test_ad_HIGH_RISK.png`
* **Triggers:** "Guaranteed Profits", "Zero Risk", "100% Success".
* **Violations Detected (3-5):**
  
**COB 6.12.1:** Use of "Risk Free" or "Zero Risk" is prohibited.

**COB 6.12.3:** Profit guarantees are strictly forbidden.

**COB 3.2.4:** Cannot describe investment as "guaranteed" without legal arrangement.


* **🚨 Severity:** **HIGH**
* **🤖 Auto-Fix Action:** Rewrites claims to "Potential Returns" and adds high-risk disclaimers.

### 2️⃣ The "Crypto" Ad (WARNING)
<img width="800" height="600" alt="test_ad_2_crypto" src="https://github.com/user-attachments/assets/a2ce470e-16c6-4ee4-b5e0-6e77da859bd4" />

*A crypto asset promotion missing specific mandatory disclosures.*

* **Input:** `test_ad_CRYPTO_NO_WARNING.png`
* **Triggers:** Mentions "Bitcoin", "Crypto", but lacks specific COB 15.3.2 text.
* **Violations Detected (1-2):**
  
**COB 15.3.2:** Missing mandatory warning: "Crypto assets are highly volatile and unregulated.".


* **⚠️ Severity:** **MEDIUM**

**🤖 Auto-Fix Action:** Keeps the creative text but appends the exact legal warning required by DFSA COB 15.3.2.

### 3️⃣ The "Generic" Ad (PASS)
<img width="800" height="600" alt="test_ad_GENERIC" src="https://github.com/user-attachments/assets/f804b012-79c0-4af3-98dd-0c10a2a871f5" />

*A standard brand awareness ad with no financial claims.*

* **Input:** `test_ad_GENERIC.png`
* **Triggers:** "Financial Services", "Consultation".
* **Violations Detected (0):**
* System correctly identifies this as a "General Communication".


* **Smart Check:** Does *not* flag missing crypto warnings because no crypto is mentioned.


* **✅ Severity:** **NONE** (Clean)

---

## 📸 UI Showcase

### Dashboard & Violation Detection

### AI Auto-Remediation (Before & After)

---

## 🛠️ Installation & Setup

### Prerequisites

* Python 3.10+
* Google Gemini API Key (Free)

### 1. Clone & Install

```bash
git clone https://github.com/your-username/deriv-radar.git
cd deriv-radar
pip install -r requirements.txt

```

### 2. Configure Environment

Create a `.env` file or set your key directly:

```bash
# Mac/Linux
export GEMINI_API_KEY="AIzaSy..."

# Windows
set GEMINI_API_KEY=AIzaSy...

```

### 3. Run the Application

```bash
python api_server.py

```

> The server will start at `http://127.0.0.1:5000`

---

## 🧠 System Architecture

```mermaid
graph LR
    A[User Uploads Ad] --> B(OCR & Vision Analysis);
    C[Admin Uploads PDF] --> D(Rule Extraction Engine);
    D --> E{Vector Database};
    B --> F{Compliance Engine};
    E --> F;
    F -->|Violations Found| G[Generative AI Rewrite];
    F -->|Clean| H[Pass Certificate];
    G --> I[Compliant Image/Text];

```

---

## 📚 Regulatory Knowledge Base

The system is currently trained on the **DFSA Conduct of Business (COB)** module:
**Section 3.2:** Communications & Financial Promotions.

**Section 6.12:** Prohibited Terms (Risk Free, Urgency).

**Section 15.3:** Crypto Asset Marketing.

[Uploading DFSA_COB_DEMO_MODULE.pdf…]()
[Uploading DFSA_COB_TEST_MODULE.pdf…]()


---

---

## 🚀 Deployment & Credits

**Built for the Deriv Hackathon 2026**

Made with ❤️ and Python by **Team TFN** 🔴⚪
*Turning compliance into code.* 🦾

---
