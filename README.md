# AI-Security-Project
Automated DevSecOps tool using Checkov and Llama-3 AI to fix Terraform vulnerabilities

# 🛡️ AI-Powered Cloud IaC Security Auto-Remediator

An automated **"Shift-Left" DevSecOps** pipeline that detects security misconfigurations in Terraform Infrastructure-as-Code (IaC) files and generates verified, compliant security patches using **Llama-3-70B** and **Checkov**.

---

## 🚀 Problem Statement
Modern enterprises deploy cloud infrastructure rapidly using Terraform. However, human misconfigurations (such as public AWS S3 buckets, unencrypted storage, or overly permissive firewall rules) remain the #1 cause of cloud data breaches. Manually reviewing and fixing these flaws slows down software engineering teams.

## 💡 Solution & Key Features
This tool integrates directly into **GitHub Actions CI/CD** pipelines to automatically catch and fix security vulnerabilities before infrastructure is deployed:
* **Deterministic Static Analysis:** Uses **Checkov** to scan Terraform (`.tf`) files against CIS AWS/Cloud security benchmarks.
* **AI-Driven Code Patching:** Feeds exact vulnerability telemetry and broken code context to **Llama-3-70B (via Groq API)** to generate secure HCL code.
* **Closed-Loop Verification Engine (Zero Hallucinations):** Automatically re-scans the AI-generated patch using Checkov in a self-correction loop (up to 3 retries) until **0 vulnerabilities** remain.
* **Automated CI/CD Integration:** Triggers automatically on code pushes via GitHub Actions with zero manual intervention.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[Developer Pushes Terraform Code] --> B[GitHub Actions CI/CD Trigger]
    B --> C[Checkov Static Security Scan]
    C -->|Vulnerabilities Found| D[Extract Failed Check IDs & Code]
    C -->|0 Issues| G[✅ Approved for Deployment]
    D --> E[Llama-3-70B AI Remediation Engine]
    E --> F[Generate fixed.tf Patch]
    F --> H{Verification Loop: Re-scan with Checkov}
    H -->|Issues Still Remain| E
    H -->|0 Vulnerabilities Verified| G
```

---

## 🛠️ Tech Stack
* **Language:** Python 3.11+
* **Infrastructure-as-Code (IaC):** Terraform (HCL)
* **Static Application Security Testing (SAST):** Checkov
* **Generative AI / LLM:** Llama-3.3-70B-Versatile (Groq Cloud API)
* **CI/CD Automation:** GitHub Actions

---

## 📂 Project Structure
```text
├── .github/
│   └── workflows/
│       └── security-bot.yml   # GitHub Actions CI/CD pipeline configuration
├── ai_fixer.py                # Core Python engine with Checkov & AI verification loop
├── insecure.tf                # Sample vulnerable Terraform configuration for testing
├── fixed.tf                   # Auto-generated & verified secure Terraform output
└── README.md                  # Project documentation
```

---

## ⚙️ How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd AI-Security-Project
   ```

2. **Install dependencies:**
   ```bash
   pip install checkov groq
   ```

3. **Set your Groq API Key:**
   * **Windows (Command Prompt):** `set GROQ_API_KEY="your_gsk_api_key_here"`
   * **Linux/Mac:** `export GROQ_API_KEY="your_gsk_api_key_here"`

4. **Run the Auto-Remediator:**
   ```bash
   python ai_fixer.py
   ```

---

## 📊 Sample Output (Before vs. After)

| Before (`insecure.tf`) | After (`fixed.tf` - Verified by Checkov) |
| :--- | :--- |
| Public read access enabled (`acl = "public-read"`), no encryption, no versioning, no public access block. | Private ACL enforced, KMS/AES256 server-side encryption enabled, bucket versioning activated, and public access blocked. |

---

## 🔒 Security Best Practices Followed
* **Zero Hardcoded Secrets:** API keys are securely injected via GitHub Encrypted Secrets (`GROQ_API_KEY`) and environment variables.
* **Guardrailed AI:** AI outputs are never trusted blindly; every generated patch must pass deterministic static analysis before acceptance.
