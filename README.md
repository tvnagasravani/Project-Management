# AI-Powered Patient Triage and Clinical Decision Support System

An integrated, secure, and explainable emergency department patient triage platform developed under the **Essentials of Project Management (MIM325DK)** curriculum at **R V College of Engineering (RVCE)**.

This system transitions standard clinical checklists into automated, data-driven diagnostic aids. By combining multi-class physiological classification with local Shapley Additive exPlanations (SHAP), the system outputs transparent patient risk ratings alongside checkable care directives.

---

## 🌟 Key Features

1. **Multi-Model Predictive Engine**: Uses gradient boosted decision trees (XGBoost) trained on a balanced population of 50,000 patient records to classify clinical urgency across five tiers:
   - *Critical* (Resuscitation required)
   - *High Risk* (Requires urgent review)
   - *Moderate Risk* (For observation)
   - *Low Risk* (Stable condition)
   - *Dischargeable* (Safe to discharge)
2. **Explainable AI (SHAP)**: Translates complex machine learning parameters into human-readable visual contributions (positive and negative risk factors) with a deterministic fallback perturbation module.
3. **Automated Clinical Recommendations**: Integrates predicted risk levels with specific vital thresholds to generate actionable task checklists for attending nurses.
4. **Administrative Audit Trails**: Logs all clinician actions (login, registration, vitals entry) in a secure MongoDB collection.
5. **Academic Report Compiler**: Programmatically compiles a 35+ page formatted Word report (`.docx`) in Times New Roman following institutional styles.

---

## 📁 Repository Structure

```
├── backend/                  # Node.js/Express API Gateway & JWT Auth
├── frontend/                 # React (Vite) Dashboard UI
├── ml-service/               # Python Flask ML Service & Model Pipeline
├── cypress-presentation/     # Cypress end-to-end presentation assets
├── AI_Patient_Triage_EPM_Report.docx  # Compiled Academic Project Report
├── generate_report.py        # Python script that compiles the report
└── run_clinical_tests.py     # Script to verify integration scenarios
```

---

## 🛠️ Tech Stack & Dependencies

- **Frontend**: React (Vite), Tailwind CSS, Chart.js, JWT state
- **Backend API**: Node.js, Express, Mongoose, bcryptjs, jsonwebtoken
- **ML Core**: Python 3.11+, Flask, Scikit-learn, XGBoost, Pandas, NumPy
- **Database**: MongoDB (Local instance)
- **E2E Testing**: Cypress Automation

---

## 🚀 Getting Started

### Prerequisites
Make sure you have the following installed on your machine:
- **Node.js** (v18+)
- **Python** (v3.10+)
- **MongoDB Community Server** (running on default port `27017`)

---

### Step 1: Clone and Initialize Git
If you have initialized this folder:
```bash
git init
# Configure your GitHub repository:
git remote add origin <your-github-repository-url>
git branch -M main
git push -u origin main
```

---

### Step 2: Set up the Python ML Service
1. Navigate to the `ml-service` directory:
   ```bash
   cd ml-service
   ```
2. Install Python packages:
   ```bash
   pip install flask pandas numpy scikit-learn xgboost gunicorn
   ```
3. Start the Flask service:
   ```bash
   python app.py
   ```
   *The ML service will start running on `http://127.0.0.1:5000`.*

---

### Step 3: Set up the Node.js Express Backend
1. Navigate to the `backend` directory:
   ```bash
   cd ../backend
   ```
2. Install Node dependencies:
   ```bash
   npm install
   ```
3. Seed the database and start the server:
   ```bash
   node server.js
   ```
   *The API backend will start on `http://127.0.0.1:5001`.*
   *Standard clinician accounts are pre-seeded:*
   - **Username**: `admin` | **Password**: `admin123` (Admin Role)
   - **Username**: `nurse` | **Password**: `nurse123` (Nurse Role)

---

### Step 4: Set up the React Frontend
1. Navigate to the `frontend` directory:
   ```bash
   cd ../frontend
   ```
2. Install UI dependencies:
   ```bash
   npm install
   ```
3. Launch the Vite dev server:
   ```bash
   npm run dev
   ```
   *Open `http://localhost:5173` in your browser to view the clean, light-themed clinician dashboard.*

---

## 🔬 System Verification & Tests
To verify system integration, you can run the automated scenarios script. In the project root, execute:
```bash
python run_clinical_tests.py
```
This tests the full Flask-Express-MongoDB loop across stable, observation, and emergency scenarios, printing out risk classifications and API latencies.

---

## 📝 Document Generation
The academic project report has been compiled programmatically. If you need to rebuild the document, run the following at the root:
```bash
python generate_report.py
```
This will compile the formatted 35+ page report named `AI_Patient_Triage_EPM_Report.docx` with custom margins, tables, and sections.

---

## 🧑‍💻 Student Information (RVCE ME Department)
- **Gaurav Bhandary M** (1RV25MPD07)
- **Chandan R** (1RV25MPD03)
- **Anand R Pissay** (1RV25MPD02)
- **Adarsh R Gowda** (1RV25MPD02)

*Under the guidance of **Dr. Mahantesh M Math**.*
