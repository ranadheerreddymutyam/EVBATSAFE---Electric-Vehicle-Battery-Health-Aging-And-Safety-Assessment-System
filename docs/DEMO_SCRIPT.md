# EV-BATSAFE — Demonstration & Verification Script

## Step 1: Launch Backend and Frontend
1. Start FastAPI backend:
   ```bash
   cd backend
   python -m uvicorn app.main:app --port 8000
   ```
2. Start React frontend:
   ```bash
   cd frontend
   npm run dev
   ```
3. Open browser at `http://localhost:5173`.

## Step 2: Dashboard & Scenario Switching
1. Note the white theme background and clear typography.
2. Select **"Elevated Thermal Stress"** from the top scenario dropdown.
3. Observe live cascade: Dashboard headline updates, temperature rises above 45°C, and active thermal advisories appear.
4. Expand the **"Calculation Disclosure"** panel at the bottom of the dashboard to view exact mathematical formulas and inputs.

## Step 3: Battery Health & Degradation
1. Navigate to **"Battery Health"** in the sidebar.
2. Verify baseline vs current envelope comparison table.
3. Navigate to **"Degradation Analysis"**.
4. Use the view toggles (`ALL`, `SOH`, `CAPACITY`, `RESISTANCE`) and cycle slider.
5. Click **"Export CSV"** to download cycle summaries.

## Step 4: Thermal & Alerts
1. Navigate to **"Thermal & Operating"**. Verify battery vs ambient overlay and Joule dissipation ($P_{\text{heat}} = I^2 R$) distinct from load power ($P = V \times I$).
2. Navigate to **"Alerts & Safety"**.
3. Acknowledge and Resolve an active alert event. Verify status updates cleanly.

## Step 5: Reports Generation
1. Navigate to **"Reports"**.
2. Click **"Generate New Assessment"**.
3. View the generated report with header *"PROTOTYPE ENGINEERING ASSESSMENT"*.
4. Click **"Printable View"** to inspect the printable HTML report.

## Step 6: MATLAB Import
1. Navigate to **"MATLAB / Data Import"**.
2. Click **"Sample CSV"** to download `sample_ev_batsafe_telemetry.csv`.
3. Upload `sample_ev_batsafe_telemetry.csv` and verify the validation preview.
4. Click **"Execute Import & Ingest"** to ingest the custom dataset.
