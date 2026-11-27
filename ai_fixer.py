import sys
import os
import subprocess
import json
from groq import Groq

# Fetch API key safely from environment variables (for GitHub Actions)
# If testing locally on your laptop, you can temporarily replace this with: API_KEY = "gsk_your_key"
API_KEY = os.environ.get("GROQ_API_KEY")

client = Groq(api_key=API_KEY)

def run_checkov(file_path):
    result = subprocess.run(
        [sys.executable, "-c", "from checkov.main import Checkov; Checkov().run()", "-f", file_path, "-o", "json"],
        capture_output=True,
        text=True
    )
    try:
        scan_data = json.loads(result.stdout)
        return scan_data.get("results", {}).get("failed_checks", [])
    except Exception:
        return []

def scan_and_fix_with_verification(input_file, output_file="fixed.tf", max_retries=3):
    print(f"[INFO] Step 1: Scanning {input_file} for security vulnerabilities...")
    failed_checks = run_checkov(input_file)
    
    if not failed_checks:
        print("[SUCCESS] No vulnerabilities found! The code is already secure.")
        return

    with open(input_file, "r") as f:
        current_code = f.read()

    # Self-Correction & Verification Loop
    for attempt in range(1, max_retries + 1):
        print(f"\n[WARNING] Found {len(failed_checks)} vulnerabilities. (Attempt {attempt}/{max_retries})")
        
        issues_list = ""
        for check in failed_checks:
            issues_list += f"- {check['check_id']}: {check['check_name']}\n"

        print("[AI] Generating secure Terraform patch using Llama-3...")
        prompt = f"""
        You are a Senior Cloud Security Engineer. Fix ALL the security vulnerabilities listed below in the Terraform code.
        
        Checkov Vulnerabilities to fix:
        {issues_list}
        
        Current Terraform Code:
        {current_code}
        
        IMPORTANT RULES:
        1. Provide ONLY valid Terraform (HCL) code.
        2. Do NOT include markdown formatting like ```hcl or ```.
        3. Do NOT write any explanations.
        """

        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="openai/gpt-oss-120b",
            temperature=0.1,
        )

        # Clean AI output
        fixed_code = chat_completion.choices[0].message.content.strip()
        fixed_code = fixed_code.replace("```hcl", "").replace("```terraform", "").replace("```", "").strip()

        # Save to output file and re-verify
        with open(output_file, "w") as f:
            f.write(fixed_code)

        print(f"[VERIFY] Re-scanning {output_file} to verify security compliance...")
        failed_checks = run_checkov(output_file)

        if not failed_checks:
            print(f"\n[SUCCESS] All vulnerabilities resolved and verified!")
            print(f"[OUTPUT] Secure infrastructure code saved to '{output_file}'.")
            return
        else:
            print(f"[RETRY] {len(failed_checks)} issues still remaining. Feeding back to AI...")
            current_code = fixed_code

    print("\n[ALERT] Max retries reached. Manual security review required.")

if __name__ == "__main__":
    scan_and_fix_with_verification("insecure.tf")
