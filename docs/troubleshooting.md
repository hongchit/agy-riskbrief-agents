# Local Setup Troubleshooting Guide

This guide covers common issues and resolutions when running the **RiskBrief Agent** locally.

---

## 🔑 Google Cloud Credentials

### Issue: "No API key or credentials provided" or "DefaultCredentialsError"
*   **Cause**: The Google GenAI Python SDK is looking for Google Vertex AI credentials or Application Default Credentials (ADC) and cannot locate them.
*   **Resolution**:
    1.  Make sure you have run `gcloud auth application-default login` on your local terminal.
    2.  Alternatively, if you are using a service account key file, verify that the `.env` file exists in the project root and references the correct absolute path:
        ```env
        GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/service-account.json
        GOOGLE_CLOUD_PROJECT=your-gcp-project-id
        ```
    3.  If you set `GOOGLE_GENAI_USE_ENTERPRISE=FALSE` in the environment, make sure to delete or unset it entirely, as setting it to any value (even `"FALSE"`) can trigger enterprise credential checks instead of ADC.

---

## 📧 SEC EDGAR User-Agent Identity Requirements

### Issue: "A valid email is required for SEC EDGAR access" or Retrieval Fails
*   **Cause**: The SEC requires all programmatic requests to declare a User-Agent containing a contact email address.
*   **Resolution**:
    *   Fill out the **SEC EDGAR Identity** card in the top-left section of the dashboard UI.
    *   Set the `DEFAULT_SEC_EMAIL` and `DEFAULT_SEC_ORGANIZATION` variables in your `.env` file to default prefill them:
        ```env
        DEFAULT_SEC_EMAIL=analyst@company.com
        DEFAULT_SEC_ORGANIZATION=Asset Management LLC
        ```

---

## 📦 Frontend Node/npm Issues

### Issue: `npm install` fails or Node compatibility errors
*   **Cause**: Node version conflicts.
*   **Resolution**:
    *   RiskBrief requires **Node.js LTS (v18 or v20)**. Check your version with `node -v`.
    *   If package locks conflict, delete `node_modules` and the lock file, then clean rebuild:
        ```bash
        cd apps/web
        rm -rf node_modules package-lock.json
        npm install
        ```

---

## 🔌 Port Conflicts & Service Startup

### Issue: FastAPI fails to start: `[Errno 98] address already in use`
*   **Cause**: Another FastAPI or Uvicorn process is already bound to port `8000`.
*   **Resolution**:
    1.  Identify and kill the process occupying port 8000:
        ```bash
        fuser -k 8000/tcp
        ```
    2.  Alternatively, kill all running Uvicorn processes:
        ```bash
        pkill -f uvicorn
        ```

---

## 📡 CORS & API Connectivity

### Issue: Dashboard stays in "Checking..." or shows "Backend: Offline"
*   **Cause**: The Next.js frontend cannot connect to the FastAPI backend.
*   **Resolution**:
    1.  Verify the backend is running (`uv run python services/api/main.py`).
    2.  Check the web browser's DevTools Network tab. If request headers show CORS blocks, verify that the frontend domain is listed under origins in `services/api/main.py` (default: `http://localhost:3000`).
    3.  If your local frontend is running on a different port, set:
        ```env
        NEXT_PUBLIC_API_URL=http://localhost:8000
        ```
