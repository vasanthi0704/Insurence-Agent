# ACORD Insurance Claims Processing Agent

This project is a **Python-based rule-driven insurance claims processing agent** that extracts structured information from an **ACORD Automobile Loss Notice PDF**, validates required fields, and determines the appropriate processing route for the claim.

The system works **locally**, requires **no API keys**, and uses **PDF text extraction + regular expressions** to simulate real-world document processing in insurance systems.

---

## 🚀 Project Overview

Insurance companies receive large volumes of claim forms in PDF format.  
This agent automates the early-stage processing by:

1. Extracting important claim details  
2. Identifying missing mandatory information  
3. Classifying and routing claims based on predefined rules  
4. Producing a clean JSON output for downstream systems  

---

## ✨ Key Features

- Reads **ACORD Automobile Loss Notice PDF**
- Extracts structured claim fields:
  - Policy Number
  - Insured Name
  - Date & Time of Loss
  - Location of Loss
  - Description of Accident
  - Vehicle Details (Year, Make, Model, VIN)
  - Estimated Damage Amount
- Detects **missing mandatory fields**
- Routes claims into:
  - **Fast-track**
  - **Standard Processing**
  - **Specialist Queue** (injury-related)
  - **Manual Review**
- Saves output as a **JSON file**
- Fully **offline & rule-based**

---

## 🗂️ Project Structure

```
Insurence-agent/
│
├── acord_claims_agent.py
├── ACORD-Automobile-Loss-Notice-12.05.16.pdf
├── output/
│   └── final_claim_result.json
└── README.md
```

---

## 🛠️ Requirements

- Python **3.9 or higher** (tested on Python 3.13)
- Required package:
```bash
pip install PyPDF2
```

---

## ▶️ How to Run

1. Place the ACORD PDF in the project directory  
2. Install dependencies  
3. Run the program  

```bash
python acord_claims_agent.py
```

---

## 📤 Output

After execution, results are saved to:

```
output/final_claim_result.json
```

---

## 🧠 Claim Routing Logic

| Condition | Route |
|--------|-------|
| Missing mandatory fields | Manual Review |
| Injury keywords detected | Specialist Queue |
| Estimated damage < 25,000 | Fast-track |
| Others | Standard Processing |



## 👩‍💻 Author

Developed as a document-processing insurance agent using Python.
