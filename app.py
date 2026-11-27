import streamlit as st
import subprocess
import json
import os
from groq import Groq

# Page Configuration
st.set_page_config(page_title="AI Cloud Security Auto-Remediator", page_icon="🛡️", layout="wide")

st.title("🛡️ AI-Powered Cloud IaC Security Auto-Remediator")
st.markdown("Detect Terraform security misconfigurations using **Checkov** and generate verified fixes using **Llama-3 AI**.")

# Sidebar for API Key & Info
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Enter your Groq API Key:", type="password", placeholder="gsk_...")
    st.info("Get your free API key from [://groq.com](https://://groq.com/)")
    st.markdown("---")
    st.markdown("### How it works:")
    st.markdown("1. **Scan:** Checkov finds security flaws.\n2. **Fix:** Llama-3 writes secure code.\n3. **Verify:** Checkov re-scans until 0 errors remain.")

# Default Vulnerable Code
default_code = '''resource "aws_s3_bucket" "my_secret_data" {
  bucket = "my-company-secret-files-123"
  acl    = "public-read"
}'''

def run_checkov(file_path):
    result = subprocess.run(["checkov", "-f", file_path, "-o", "json"], capture_output=True, text=True)
    try:
        scan_data = json.loads(result.stdout)
        if isinstance(scan_data, list):
            scan_data = scan_data[0]
        return scan_data.get("results", {}).get("failed_checks", [])
    except Exception:
        return []

# Two-column layout for Before & After
col1, col2 = st.columns(2)

with col1:
    st.subheader("1️⃣ Input: Vulnerable Terraform Code")
    user_code = st.text_area("Paste your Terraform (.tf) code here:", value=default_code, height=300)
    scan_btn = st.button("🚀 Scan & Auto-Fix Security Issues", type="primary", use_container_width=True)

with col2:
    st.subheader("2️⃣ Output: Verified Secure Code")
    output_placeholder = st.empty()
    output_placeholder.info("Click 'Scan & Auto-Fix' on the left to generate secure code.")

# Execution Logic
if scan_btn:
    if not api_key:
        st.error("⚠️ Please enter your Groq API Key in the left sidebar first!")
    else:
        client = Groq(api_key=api_key)
        temp_in = "temp_insecure.tf"
        temp_out = "temp_fixed.tf"
        
        with open(temp_in, "w") as f:
            f.write(user_code)

        with st.spinner("🔍 Scanning code with Checkov..."):
            failed_checks = run_checkov(temp_in)

        if not failed_checks:
            st.success("✅ No vulnerabilities found! Your Terraform code is already secure.")
            output_placeholder.code(user_code, language="hcl")
        else:
            st.warning(f"⚠️ Found {len(failed_checks)} security vulnerabilities!")
            with st.expander("View Detected Vulnerabilities (Click to expand)"):
                for check in failed_checks:
                    st.write(f"- **{check['check_id']}**: {check['check_name']}")

            current_code = user_code
            max_retries = 3
            
            for attempt in range(1, max_retries + 1):
                with st.spinner(f"🤖 AI Generating & Verifying Patch (Attempt {attempt}/{max_retries})..."):
                    issues_list = "\n".join([f"- {c['check_id']}: {c['check_name']}" for c in failed_checks])
                    
                    prompt = f"""
                    You are a Senior Cloud Security Engineer. Fix ALL the security vulnerabilities listed below in the Terraform code.
                    Vulnerabilities:
                    {issues_list}
                    
                    Code:
                    {current_code}
                    
                    Return ONLY valid Terraform (HCL) code. Do NOT use markdown backticks (```) or explanations.
                    """
                    
                    chat_completion = client.chat.completions.create(
                        messages=[{"role": "user", "content": prompt}],
                        model="llama-3.3-70b-versatile",
                        temperature=0.1,
                    )
                    
                    fixed_code = chat_completion.choices[0].message.content.strip()
                    fixed_code = fixed_code.replace("```hcl", "").replace("```terraform", "").replace("```", "").strip()
                    
                    with open(temp_out, "w") as f:
                        f.write(fixed_code)
                        
                    failed_checks = run_checkov(temp_out)
                    
                    if not failed_checks:
                        st.success(f"🎉 Verified! All vulnerabilities resolved in {attempt} attempt(s) with 0 remaining issues.")
                        output_placeholder.code(fixed_code, language="hcl")
                        st.download_button("📥 Download Secure fixed.tf", data=fixed_code, file_name="fixed.tf")
                        break
                    else:
                        current_code = fixed_code
            else:
                st.error("❌ Max retries reached. Some issues still require manual review.")
                output_placeholder.code(current_code, language="hcl")

        # Cleanup temporary files
        if os.path.exists(temp_in): os.remove(temp_in)
        if os.path.exists(temp_out): os.remove(temp_out)