![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white) ![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white) ![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white) ![TailwindCSS](https://img.shields.io/badge/tailwindcss-%2338B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white) ![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
---

# 🛡️ Deriv Regulatory Radar v3.1

### AI-Powered DFSA Compliance & Auto-Remediation System

> **"From 3 weeks of legal review to 30 seconds of AI automation."**

---

## 🎥 Live Demo
<img width="1010" height="908" alt="image" src="https://github.com/user-attachments/assets/90248b7e-351d-4c9a-b6c1-80a513c7bf6e" />
<img width="1219" height="910" alt="image" src="https://github.com/user-attachments/assets/615775ae-ec56-4b05-bb8f-f3f4bbf292e1" />
<img width="607" height="857" alt="image" src="https://github.com/user-attachments/assets/d8c2ca68-c256-42f6-859f-d7b8b7f130a4" />
<img width="836" height="717" alt="image" src="https://github.com/user-attachments/assets/0aa67cef-0c3a-4eb0-b2db-fab3616f835b" />
<img width="1185" height="895" alt="image" src="https://github.com/user-attachments/assets/3c018b25-ff0f-4933-9a2e-e76326bf856f" />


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

DUBAI FINANCIAL SERVICES
AUTHORITY
CONDUCT OF BUSINESS (COB)
TEST MODULE
Version: v2024.1
Effective Date: February 07, 2026
Purpose: Testing & Demonstration
Classification: PublicTABLE OF CONTENTS
Section Page
3.2 Communications and Financial Promotions 3
6.12 Prohibited Terms in Financial Promotions 5
6.16 Risk Warnings 7
15.3 Crypto Assets Marketing 93.2 Communications and Financial Promotions
COB 3.2.1 General communication standards
An Authorised Firm must ensure that any communication to a Person in relation to a
Financial Product or Financial Service:
(a) is clear, fair and not misleading; and
(b) does not contain any false or deceptive statement.
COB 3.2.2 Unfair comparisons
An Authorised Firm must not make a comparison in a Financial Promotion unless the
comparison is meaningful and presented in a fair and balanced way.
COB 3.2.3 Past performance
An Authorised Firm must ensure that any Financial Promotion containing information on
past performance:
(a) covers a period of at least 5 years, or the whole period for which the Financial Product
has been offered if less than 5 years;
(b) clearly states that past performance is not a reliable indicator of future results; and
(c) is based on complete 12-month periods.
COB 3.2.4 Guaranteed returns
An Authorised Firm must not describe an investment as "guaranteed" unless there is a
legally enforceable arrangement with a third party who undertakes to meet the claim in full.
COB 3.2.5 Exaggerated benefits
An Authorised Firm must not use terms such as "guaranteed profits", "risk-free", "zero
risk", or "cannot lose" in any Financial Promotion unless such claims can be substantiated
with legally binding guarantees.6.12 Prohibited Terms in Financial Promotions
COB 6.12.1 Use of "Risk Free"
An Authorised Firm must not use the term "risk free" or "zero risk" in any Financial
Promotion unless the investment is government-backed or covered by a deposit insurance
scheme.
COB 6.12.2 Mandatory risk warning
An Authorised Firm must include the following risk warning in all Financial Promotions:
"This financial product may not be suitable for all investors. You may lose all or part of your
investment."
COB 6.12.3 Profit guarantees
An Authorised Firm must not claim or imply guaranteed profits, certain returns, or specific
percentage gains unless backed by a legally binding agreement with a creditworthy
guarantor.
COB 6.12.4 Superlative claims
An Authorised Firm must not use superlative terms such as "best", "highest returns",
"number one", or "safest" unless such claims can be objectively verified and are based on
independently audited data.
COB 6.12.5 Urgency tactics
An Authorised Firm must not create artificial urgency through phrases such as "invest
now", "limited time offer", "last chance", or "act immediately" unless genuinely time-limited
and clearly explained.6.16 Risk Warnings
COB 6.16.1 General risk warning requirement
An Authorised Firm must ensure that all Financial Promotions contain appropriate risk
warnings that are:
(a) clear and prominent;
(b) not obscured by other content;
(c) in a font size no smaller than the main text; and
(d) positioned where they are likely to be read.
COB 6.16.2 Specific warnings for high-risk products
For investments classified as high-risk, the Authorised Firm must include a warning
stating:
"WARNING: This is a high-risk investment. You should be prepared to lose all the money
you invest. This product may not be suitable for most retail investors."
COB 6.16.3 Leveraged products warning
For leveraged or derivative products, the warning must state:
"WARNING: Leveraged products can result in losses that exceed your initial investment.
You should only invest if you fully understand and can afford these risks."15.3 Crypto Assets Marketing
COB 15.3.1 Crypto asset promotion restrictions
An Authorised Firm promoting crypto assets must:
(a) not use terms suggesting regulatory protection where none exists;
(b) clearly disclose the unregulated nature of the assets if applicable;
(c) include warnings about high volatility and potential for total loss; and
(d) not compare crypto assets to traditional investments without clear disclaimers.
COB 15.3.2 Mandatory crypto asset warning
All promotions of crypto assets must include:
"WARNING: Crypto assets are highly volatile and unregulated. You could lose all your
invested capital. This product is not suitable for most investors."
COB 15.3.3 Prohibited crypto claims
An Authorised Firm must not:
(a) guarantee any specific returns on crypto investments;
(b) claim crypto assets are "safe" or "low-risk";
(c) suggest crypto investments are suitable for all investors;
(d) use phrases like "get rich quick" or "passive income guaranteed"; or
(e) compare historical crypto performance to predict future results without clear
disclaimers.

---

---

## 🚀 Deployment & Credits

**Built for the Deriv Hackathon 2026**

Made with ❤️ and Python by **Team TFN** 🔴⚪
*Turning compliance into code.* 🦾

---
