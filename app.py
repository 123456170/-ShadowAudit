import streamlit as st
import pandas as pd
import json
from datetime import datetime

st.set_page_config(
    page_title="ShadowAudit",
    page_icon="🕵️",
    layout="wide"
)

st.title("🕵️ ShadowAudit")
st.subheader("AI Asset Discovery & Shadow IT Detection Agent")

st.markdown("""
Analyze discovered technology assets and generate Shadow IT findings.
This demo runs completely offline and does not require any API keys.
""")

sample_data = """asset_name,department,owner,data_access,internet_exposed,patch_status,monthly_cost
Personal Dropbox,Marketing,John Smith,High,Yes,Unknown,45
Unmanaged Laptop,Finance,Sarah Khan,Medium,No,Outdated,0
AWS Test Account,Engineering,Ali Ahmed,High,Yes,Unknown,250
Internal FTP Server,Operations,Mike Lee,High,Yes,Outdated,0
Personal iPhone,Sales,Emma Wilson,Medium,Yes,Unknown,0
"""

asset_input = st.text_area(
    "Paste Asset Data (CSV Format)",
    value=sample_data,
    height=250
)

def classify_asset(name):
    n = name.lower()

    if "dropbox" in n or "drive" in n or "slack" in n:
        return "rogue_saas"

    if "aws" in n or "azure" in n or "gcp" in n:
        return "shadow_cloud_account"

    if "iphone" in n or "android" in n or "personal" in n:
        return "personal_device"

    if "server" in n or "ftp" in n:
        return "unauthorized_service"

    return "unmanaged_endpoint"

def calculate_risk(data_access, internet_exposed, patch_status):
    score = 1

    if data_access.lower() == "high":
        score += 4
    elif data_access.lower() == "medium":
        score += 2

    if internet_exposed.lower() == "yes":
        score += 2

    if patch_status.lower() in ["outdated", "unknown"]:
        score += 2

    return min(score, 10)

def determine_action(risk):
    if risk >= 9:
        return "TERMINATE"
    elif risk >= 6:
        return "ISOLATE"
    return "ADOPT"

def action_steps(action):
    if action == "ADOPT":
        return [
            "Register asset in CMDB",
            "Assign business owner",
            "Enroll in endpoint management",
            "Apply security baselines",
            "Schedule compliance review"
        ]

    if action == "ISOLATE":
        return [
            "Move asset to quarantine VLAN",
            "Restrict internet access",
            "Perform security assessment",
            "Validate business justification",
            "Approve or decommission asset"
        ]

    return [
        "Disable access immediately",
        "Revoke credentials and tokens",
        "Remove network connectivity",
        "Archive required business data",
        "Decommission and document closure"
    ]

if st.button("Run ShadowAudit"):

    try:
        df = pd.read_csv(pd.io.common.StringIO(asset_input))

        findings = []
        department_summary = {}

        for _, row in df.iterrows():

            category = classify_asset(str(row["asset_name"]))

            risk = calculate_risk(
                str(row["data_access"]),
                str(row["internet_exposed"]),
                str(row["patch_status"])
            )

            action = determine_action(risk)

            critical = (
                str(row["data_access"]).lower() == "high"
                and str(row["internet_exposed"]).lower() == "yes"
            )

            finding = {
                "asset_name": row["asset_name"],
                "category": category,
                "risk_score": risk,
                "severity": "CRITICAL" if critical else "NORMAL",
                "probable_business_owner": row["owner"],
                "department": row["department"],
                "recommended_action": action,
                "action_steps": action_steps(action)
            }

            findings.append(finding)

            dept = row["department"]

            if dept not in department_summary:
                department_summary[dept] = {
                    "total_shadow_assets": 0,
                    "estimated_monthly_saas_spend_leakage": 0,
                    "risk_categories": {}
                }

            department_summary[dept]["total_shadow_assets"] += 1
            department_summary[dept]["estimated_monthly_saas_spend_leakage"] += float(
                row["monthly_cost"]
            )

            department_summary[dept]["risk_categories"][category] = (
                department_summary[dept]["risk_categories"].get(category, 0) + 1
            )

        heatmap = []

        for dept, values in department_summary.items():

            top_category = max(
                values["risk_categories"],
                key=values["risk_categories"].get
            )

            heatmap.append({
                "department": dept,
                "total_shadow_assets": values["total_shadow_assets"],
                "top_risk_category": top_category,
                "estimated_monthly_saas_spend_leakage":
                    values["estimated_monthly_saas_spend_leakage"]
            })

        output = {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "findings": findings,
            "shadow_it_heat_map": heatmap
        }

        st.success("Analysis completed")

        st.json(output)

    except Exception as e:
        st.error(f"Error processing data: {e}")