SF Nexus v1.0 — Web version

Local testing:
  python -m pip install -r requirements.txt
  python -m streamlit run SF_Nexus_Web.py
Requires GEMINI_API_KEY in your environment (already configured on your laptop).

To publish:
1. Create a GitHub repository and upload SF_Nexus_Web.py, requirements.txt,
   .streamlit/config.toml and .gitignore. Never upload your API key.
2. Sign in at https://share.streamlit.io/ and connect your GitHub account.
3. Create app, pick repository and SF_Nexus_Web.py as main file.
4. In Advanced settings / Secrets, set:
   GEMINI_API_KEY = "YOUR_OWN_KEY"
   Replace placeholder privately. Do not enable billing in Google AI Studio.
5. Deploy and use the actual generated public link after testing.

Free-tier quotas apply to the entire Gemini project. The app limits each
browser session to 15 attempted questions; that is not a global abuse limit.
A refresh/new session can reset it. Keep provider billing disabled, monitor
usage and revoke the key if needed. No campus-specific data is integrated yet.
