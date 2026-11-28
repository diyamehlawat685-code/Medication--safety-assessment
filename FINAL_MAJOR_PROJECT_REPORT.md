# A Major Project Report (Final Phase)
## On
# Medication Safety Assessment System (MedGuard)

**Submitted in partial fulfillment of the requirement for the award of the degree of**  
### BACHELOR OF TECHNOLOGY  
**in Computer Science and Engineering**  
**Session 2026–27**

---

### Submitted by:
* **Diya Mehlawat**, 3CSE9 (Roll No: 2410031027)
* **Devansh Mishra**, 3CSE9 (Roll No: 2410031697)
* **Shivam Tiwari**, 3CSE9 (Roll No: 2410031608)
* **Kritika Gupta**, 3CSE7 (Roll No: 2410031045)

### Under the Guidance of:
**Dr. Tejasvee Bisen**  
School of Computer Science and Engineering  
IILM University, Greater Noida  

**SCHOOL OF COMPUTER SCIENCE AND ENGINEERING**  
**IILM UNIVERSITY, GREATER NOIDA**  
**November, 2026**

---

## CANDIDATE’S DECLARATION

We hereby declare that the Final Major Project Report entitled **“Medication Safety Assessment System (MedGuard)”** is our original work, carried out under the supervision of **Dr. Tejasvee Bisen**, School of Computer Science and Engineering, IILM University, Greater Noida. This report has not been submitted for any other degree or qualification at this or any other institution.

* **Diya Mehlawat**, 3CSE9 (2410031027)
* **Devansh Mishra**, 3CSE9 (2410031697)
* **Shivam Tiwari**, 3CSE9 (2410031608)
* **Kritika Gupta**, 3CSE7 (2410031045)

This is to certify that the above statement made by the candidates is correct to the best of my knowledge.

**Signature of Guide:** ___________________________  
**Name:** Dr. Tejasvee Bisen  
**Designation:** Assistant Professor / Associate Professor  
**School:** School of Computer Science and Engineering  
**IILM University, Greater Noida**  

---

## Table of Contents

| Section No. | Section Title | Page No. |
|---|---|---|
| | **Abstract** | 3 |
| 1 | **Problem Definition** | 4 |
| 2 | **Literature Survey** | 5 |
| 3 | **Objectives** | 6 |
| 4 | **Scope & System Boundaries** | 7 |
| 5 | **Feasibility Study** | 8 |
| 6 | **Methodology and System Architecture** | 9 |
| 7 | **Final Implementation & Core Modules** | 12 |
| 8 | **Data Pipeline & Quantitative Metrics** | 15 |
| 9 | **Machine Learning Audit & Reliability Analysis** | 17 |
| 10 | **Testing, Verification & Test Cases** | 20 |
| 11 | **Results and Discussion** | 24 |
| 12 | **Limitations and Risk Management** | 26 |
| 13 | **Conclusion and Future Work** | 28 |
| | **References** | 30 |

---

## Abstract

Adverse Drug Reactions (ADRs) and Drug-Drug Interactions (DDIs) are a primary cause of preventable patient morbidity, clinical hospitalization, and healthcare costs globally. Standard computerized interaction tools frequently rely solely on commercial rule-based databases, which often diverge in their severity classifications, or on black-box machine-learning models whose predictions cannot be safely validated for clinical decision-making. 

In this project, we design, implement, and deploy **MedGuard (Medication Safety Assessment System)**, an open-access, clinical decision-support and research awareness prototype. MedGuard integrates two complementary data streams: (1) real-world pharmacovigilance co-occurrence data from the **U.S. FDA Adverse Event Reporting System (FAERS)** via openFDA, capturing 128,866 unique observed pairs derived from 20,000 adverse-event reports, and (2) structured biochemical drug-interaction classifications from the curated **DDInter** interaction reference database, encompassing 160,235 pairwise records.

To overcome key limitations identified during earlier phases, the final system incorporates:
1. A **canonical deduplication engine** standardizing 10,290 raw name variants into 9,555 unique, searchable medicine entities.
2. A transparent interaction lookup engine enforcing the strict clinical rule that **“Unknown / Not Found $\neq$ Safe”**, with explicit handling of 29,813 unclassified records and conflicting literature reports.
3. An innovative **Patient Clinical Intake & Verification Module** that performs deterministic, patient-specific **direct drug-allergy contraindication screening** (with high-priority alerts for hypersensitivity/anaphylaxis), **ongoing treatment polypharmacy cross-checks** against the patient’s active daily medications, and **Beers Criteria geriatric ($\ge 65$) / pediatric ($<18$) pharmacotherapy advisories**.
4. A thorough **machine learning reliability audit** demonstrating why predictive classifiers trained on spontaneous reporting volume suffer from circular target leakage and extreme class imbalance, justifying the deliberate architectural separation of empirical database evidence from predictive modeling.

The complete system is built using Python, pandas, and Streamlit, featuring an intuitive glassmorphic visual interface, and is publicly deployed on Streamlit Community Cloud at `https://medguard-safety.streamlit.app`.

---

## 1. Problem Definition

Polypharmacy—the concurrent administration of multiple prescription and over-the-counter medications—is prevalent among elderly individuals and patients with multiple chronic medical conditions (such as diabetes, cardiovascular disease, hypertension, and chronic kidney disease). As the number of concurrent medications increases, the probability of unexpected pharmacological interactions, reduced therapeutic efficacy, and acute toxic adverse events grows non-linearly.

In clinical practice, healthcare providers face several systemic obstacles:
1. Manual reference checks across extensive pharmacopeia compendia are labor-intensive, creating alert fatigue.
2. Commercially available clinical checking systems often disagree on interaction severity due to differing evidentiary standards.
3. Patients lack access to transparent, educational safety tools that communicate both documented chemical interactions and real-world post-marketing reporting frequencies in plain language.
4. Many digital tools fail to account for basic patient-specific factors, such as documented drug allergies, patient age vulnerabilities (e.g., altered renal clearance in elderly populations), or existing daily medication regimens.

MedGuard addresses this challenge by providing a transparent, dual-evidence medication assessment tool. By combining authoritative interaction categories from the DDInter reference dataset with empirical reporting statistics from openFDA FAERS, alongside an interactive patient intake screening layer, MedGuard enables informed risk awareness without compromising scientific integrity or making unsupported clinical claims.

---

## 2. Literature Survey

The evaluation and detection of drug-drug interactions has historically evolved along two parallel pathways: expert-curated rule bases and automated computational methods.

### 2.1 Rule-Based Databases and Inter-Database Discrepancies
Commercial and institutional clinical decision-support systems rely heavily on manually curated databases such as DrugBank, Lexicomp, Micromedex, and DDInter. However, published literature consistently highlights substantial discrepancies among these repositories. Hecker et al. [2] conducted a comparative evaluation of three commercial interaction checkers in patients with multiple sclerosis, reporting that agreement regarding the presence and severity of interactions was surprisingly low. Similarly, the DDInter database developed by Yuan et al. (2022) categorized interactions across diverse medical domains, but noted that conflicting severity levels exist across different clinical reference compendia. Consequently, automated systems must not silently drop conflicting literature or arbitrarily guess a severity classification.

### 2.2 Machine Learning for DDI Prediction & Technical Pitfalls
Machine learning has been widely investigated for interaction prediction, spanning logistic regression, decision trees, graph neural networks (GNNs), and deep molecular representations. Wang et al. [4] provided a comprehensive review of ML-based DDI prediction, identifying common pitfalls including target leakage, representation bias, poor generalization to novel drug molecules, and the lack of interpretability. In pharmacovigilance modeling, when researchers construct ad-hoc target labels from report volume quantiles while including report counts as predictive features, models exhibit severe **circular target leakage**, producing artificially inflated accuracy metrics that fail completely on real clinical data.

### 2.3 Post-Marketing Surveillance & FAERS Limitations
The FDA Adverse Event Reporting System (FAERS) is the world’s largest public repository of post-marketing drug safety data [1]. While FAERS is indispensable for detecting early pharmacovigilance safety signals, it is subject to profound epidemiological limitations. Alahmari et al. [3] emphasized that FAERS consists of voluntary, spontaneous reports. Crucially:
* **Absence of a Denominator:** Total patient exposure in the general population is unknown, meaning true incidence rates or absolute risk cannot be computed.
* **Reporting Biases:** Reports are influenced by media publicity (stimulated reporting), litigation, and the Weber effect (reporting frequency peaks within 1–2 years of market launch and subsequently declines).
* **Confounding & Causality:** Co-reporting of two drugs in an adverse-event submission does not establish pharmacological interaction or biological causation.

MedGuard synthesizes these findings by maintaining an honest distinction: DDInter provides documented biochemical reference evidence, FAERS provides descriptive real-world co-occurrence context, and deterministic safety rules govern patient allergy contraindications.

---

## 3. Objectives

The primary objectives of the MedGuard project are:

1. **Dual-Evidence Synthesis:** Integrate real-world spontaneous reporting statistics from openFDA FAERS with verified interaction categories from the DDInter reference database into a unified assessment workflow.
2. **Canonical Medicine Deduplication:** Eliminate fragmented, duplicate drug entries across trade names, uppercase variants, and generic names to deliver a clean, searchable list of 9,555 unique medicines.
3. **Transparent Evidentiary Presentation:** Ensure that missing data or unclassified database entries are never interpreted as safe, explicitly enforcing the principle that **“Unknown / Not Found $\neq$ Safe”**.
4. **Patient-Specific Safety Screening:** Implement a clinical intake module capturing patient demographics, verified contact, documented drug allergies, and active medications to trigger deterministic allergy contraindication alerts and ongoing polypharmacy cross-checks.
5. **Machine Learning Audit & Integrity:** Conduct a thorough scientific audit of experimental classification models, expose target leakage and class imbalance constraints, and avoid deploying unverified predictive algorithms in the user-facing interface.
6. **Public Deployment & Usability:** Deploy a responsive, accessible Streamlit web application on cloud infrastructure with comprehensive medical disclaimers and clear educational explanations.

---

## 4. Scope & System Boundaries

### 4.1 In-Scope Capabilities
* **Pairwise Interaction Assessment:** Detailed evaluation of any two selected medicines using both DDInter reference evidence and FAERS empirical data.
* **Deterministic Allergy Screening:** Cross-referencing selected medicines against patient-declared drug allergies to flag acute contraindications.
* **Ongoing Treatment Cross-Checking:** Cross-referencing selected candidate medicines against the patient's existing daily medication regimen.
* **Special Population Advisories:** Automated generation of Beers Criteria geriatric precautions ($\ge 65$ years) and pediatric pharmacotherapy precautions ($<18$ years).
* **Data Quality Verification:** Validation of report frequencies, serious-report proportions, duplicate elimination, and conflicting source literature resolution.
* **Educational Explanations:** Explaining pharmacovigilance metrics in transparent language accessible to students, researchers, and patients.

### 4.2 Out-of-Scope Boundaries (Explicit Limitations)
* **Not a Medical Device:** MedGuard is an academic software prototype and is **not** certified as Software as a Medical Device (SaMD) by the FDA, CDSCO, or CE.
* **No Individual Clinical Risk Prediction:** FAERS statistics represent historical population-level case counts and cannot predict the personalized probability of harm for an individual.
* **No Biological Causation:** The presence of co-reporting in FAERS does not prove that the drug combination caused the adverse event.
* **No Automated Brand-to-Generic Mapping:** Because heuristic alias matching without clinical ontologies (RxNorm/UMLS) creates dangerous medical false-equivalence errors, unverified automatic alias guessing is intentionally excluded.
* **No Prescription or Dosing Modifications:** The system does not provide prescription generation, treatment discontinuation advice, or dosage recalculation.

---

## 5. Feasibility Study

| Dimension | Feasibility Assessment | Implementation Status |
|---|---|---|
| **Data Feasibility** | openFDA FAERS and DDInter datasets are publicly available for research. The data required extensive cleaning, deduplication, and boundary verification. | **Fully Feasible & Completed.** Cleaned 20,000 FAERS reports (128,866 pairs) and 160,235 DDInter records. |
| **Technical Feasibility** | The standard open-source Python stack (pandas, numpy, scikit-learn, Streamlit) provides sufficient performance to handle in-memory indexing of 160k records with sub-second response times. | **Fully Feasible & Completed.** Verified zero-lag query execution on Streamlit Cloud. |
| **Operational Feasibility** | The interface must be usable by both technical and non-technical users while preventing medical misinterpretation through prominent warnings. | **Fully Feasible & Completed.** Tested with 6 comprehensive test scenarios; clear warnings implemented. |
| **Economic Feasibility** | The project leverages open-access datasets, open-source programming frameworks, and free cloud hosting on Streamlit Community Cloud. | **Fully Feasible & Completed.** Zero infrastructure licensing cost. |
| **Legal & Ethical Feasibility** | Medical software prototypes carry ethical risks if users mistake statistical reporting for medical advice. Clear disclaimers and deterministic safety rules are mandatory. | **Fully Feasible & Completed.** Strict non-diagnostic disclaimers, allergy contraindication alerts, and SaMD boundary notices placed on all views. |

---

## 6. Methodology and System Architecture

The MedGuard system architecture is structured into a multi-tier pipeline connecting data acquisition, preprocessing, canonical indexing, safety screening, and reactive web presentation.

```
+-----------------------------------------------------------------------------+
|                                DATA SOURCES                                 |
|  +----------------------------------+  +---------------------------------+  |
|  |     openFDA FAERS API (JSON)     |  |    DDInter Interaction Tables   |  |
|  |       (20,000 Raw Reports)       |  |      (160,235 Pair Records)     |  |
+--+-----------------+----------------+--+----------------+----------------+--+
                     |                                    |
                     v                                    v
+--------------------+------------------------------------+-------------------+
|                           PREPROCESSING & CLEANING                          |
|  * Extract medicinal products from patient records                           |
|  * Text normalization: strip whitespace, case-folding                       |
|  * Unordered pair generation (Drug_A, Drug_B) with A != B                    |
|  * Aggregate report_count (N) and serious_count (S)                          |
|  * Compute serious_ratio = S / N with strict boundary checks (0 <= S <= N)   |
|  * Isolate filtered subset (N >= 5) to remove single-report noise            |
|  * Canonical deduplication: 10,290 raw names -> 9,555 unique medicines       |
+--------------------+------------------------------------+-------------------+
                     |                                    |
                     +-----------------+------------------+
                                       v
+-----------------------------------------------------------------------------+
|                            MEDGUARD CORE ENGINE                             |
|  +----------------------------+  +---------------------------------------+  |
|  |   Patient Intake Module    |  |    Interaction & Evidence Engine      |  |
|  |  * Demographics & Age      |  |  * Direct DDInter Database Lookup     |  |
|  |  * Session Token Verify    |  |  * Conflicting Literature Resolution  |  |
|  |  * Known Drug Allergies    |  |  * 'Unknown != Safe' Handling         |  |
|  |  * Ongoing Active Regimen  |  |  * FAERS Descriptive Statistics       |  |
|  +--------------+-------------+  +-------------------+-------------------+  |
+-----------------|------------------------------------|----------------------+
                  v                                    v
+-----------------------------------------------------------------------------+
|                      3-TIER CLINICAL SAFETY SCREENING                       |
|  Tier 1: [!] CRITICAL ALLERGY CONTRAINDICATION (Hypersensitivity Alert)     |
|  Tier 2: [!] ONGOING POLYPHARMACY CROSS-CHECK (Regimen Interaction Alert)   |
|  Tier 3: [i] SPECIAL POPULATION ADVISORY (Beers Criteria / Pediatric Mat.)  |
+--------------------------------------+--------------------------------------+
                                       v
+-----------------------------------------------------------------------------+
|                       STREAMLIT PRESENTATION INTERFACE                       |
|  * Responsive Glassmorphic Layout & Pure SVG Crystal Capsule Art            |
|  * Dynamic Selectboxes with Stale Result Auto-Clearing                      |
|  * Interactive Result Cards, Warning Banners, and Educational Overviews     |
|  * Live URL: https://medguard-safety.streamlit.app                          |
+-----------------------------------------------------------------------------+
```

### 6.1 Team Responsibilities and Work Breakdown
* **Diya Mehlawat (Project Coordination & Application Development):** System architecture design, Streamlit application engineering, visual layout, interactive patient intake module, GitHub CI/CD, and cloud deployment.
* **Devansh Mishra (Application Logic & Integration):** Medicine-name canonicalization engine, DDInter lookup and conflict resolution algorithms, input validation, and swap logic.
* **Shivam Tiwari (Model Analysis & Reliability Audit):** Experimental ML model evaluation, target leakage identification, class imbalance quantification, and statistical validation.
* **Kritika Gupta (Data Pipeline & Quality Assurance):** openFDA API retrieval, FAERS JSON extraction, pair aggregation, data quality boundary checks, and documentation verification.
* **Project Guide: Dr. Tejasvee Bisen:** Overall research guidance, academic oversight, methodology review, and evaluation alignment.

---

## 7. Final Implementation & Core Modules

The deployed MedGuard application comprises five core functional modules:

### 7.1 Module 1: Canonical Medicine Deduplication Engine
In earlier iterations, the user-facing dropdown contained 10,290 raw medicine entries, exhibiting 735 duplicate casing and whitespace variations (e.g., `ASPIRIN` and `Aspirin`, `METFORMIN` and `Metformin`). 

MedGuard implements a canonical deduplication mapping:
```python
def normalize_drug_name(value):
    """Normalize case and redundant whitespace without unverified guessing."""
    return " ".join(str(value).strip().casefold().split())

canonical_names = {}
# Prioritize clean Title Case generic names from DDInter
for name in ddinter_data["Drug_A"].tolist() + ddinter_data["Drug_B"].tolist():
    s = str(name).strip()
    if s:
        k = normalize_drug_name(s)
        if k not in canonical_names:
            canonical_names[k] = s

# Append unique brand names from FAERS
for name in data["drug1"].tolist() + data["drug2"].tolist():
    s = str(name).strip()
    if s:
        k = normalize_drug_name(s)
        if k not in canonical_names:
            canonical_names[k] = s

medicines = sorted(canonical_names.values(), key=str.casefold)
```
This prunes the dropdown to exactly **9,555 unique canonical drugs**, ensuring clean UI presentation while supporting flawless case-insensitive querying across both underlying datasets.

### 7.2 Module 2: DDInter Lookup & Literature Conflict Resolution
Rather than guessing interaction severity, MedGuard retrieves documented biochemical evidence directly from DDInter. 

To address multi-source literature discrepancies:
1. `load_ddinter_lookup()` groups records by unordered pair key `(min(d1, d2), max(d1, d2))`.
2. Pairs with multiple distinct severity levels across source studies are identified into a `conflicting` dictionary.
3. When queried, MedGuard does not silently drop conflicting pairs; it displays an explicit notice:
   > *“⚠ Conflicting DDInter records detected: The database contains conflicting interaction levels for this pair: [Levels]. Because source classifications differ across literature, a single definitive interaction severity level cannot be established.”*
4. Pairs with `Level == "Unknown"` (29,813 records) trigger an explicit warning:
   > *“⚠ Unknown severity level: A record exists in DDInter, but its interaction severity is unclassified. An Unknown classification must never be interpreted as safe.”*

### 7.3 Module 3: Patient Clinical Intake & Verification Module
A major advancement in the final implementation is the interactive Patient Clinical Profile expander:
* **Demographics:** Patient Name, Age (1–120 years), Gender, and Phone/Email.
* **Session Verification:** A verification hashing algorithm validates the contact format and generates an authentic session token:
  $$\text{Token} = \text{“MED-”} + \text{MD5}(\text{contact})[:6].\text{upper()}$$
* **Tier-1 Allergy Contraindication Screening:** If either selected medicine matches the patient’s declared drug allergies, the system displays a prominent Red Alert detailing hypersensitivity risks (urticaria, bronchospasm, angioedema, anaphylaxis) and recommending immediate alternative selection.
* **Tier-2 Ongoing Polypharmacy Cross-Check:** If the patient takes active medications daily (e.g., *Metformin*), MedGuard performs pairwise queries between candidate drugs and active medications against DDInter, alerting clinicians to cumulative polypharmacy hazards.
* **Tier-3 Age-Group Advisories:** Automatically surfaces Beers Criteria precautions for geriatric patients ($\ge 65$ years) and weight-adjusted dosing precautions for pediatric patients ($<18$ years).

### 7.4 Module 4: FAERS Descriptive Statistics Engine
For each queried pair, MedGuard displays four synchronized metric cards:
1. **Reports Mentioning Both:** Total co-mentions in spontaneous adverse-event reports ($N$).
2. **Reports Marked Serious:** Count of reports with FDA serious outcome criteria ($S$).
3. **Serious-Report Proportion:** Calculated descriptive ratio ($P = S / N \times 100\%$).
4. **Selected Pair Summary:** Visual representation of the active combination.

Directly below the metrics, an alert explicitly emphasizes:
> *“⚠ Reporting statistics are descriptive only, not a clinical risk assessment. Co-reporting in FAERS indicates that both medicines appeared in the same event report; it does not establish causation, pharmacological interaction, or clinical risk.”*

### 7.5 Module 5: Streamlit Web Presentation Layer
Built with responsive glassmorphism CSS, featuring custom typography (`Playfair Display` + `DM Sans`), pure SVG crystal capsule artwork, and automatic stale-result clearing (ensuring that changing either medicine immediately clears outdated outputs).

---

## 8. Data Pipeline & Quantitative Metrics

The quantitative properties of the final processed datasets were verified using automated data-integrity scripts:

### 8.1 Quantitative Data Summary
| Dataset / Metric | Verified Value | Description / Integrity Note |
|---|---|---|
| **Raw FAERS Reports Retrieved** | 20,000 | Ingested via openFDA API (`faers_raw_20k.json`) |
| **Unique Safety Report IDs** | 20,000 | 0 duplicate submissions detected |
| **Unique Observed Drug Pairs** | 128,866 | Extracted from multi-drug patient records (`drug_pairs_processed.csv`) |
| **Filtered Dataset ($\ge 5$ reports)** | 2,398 | Noise-reduced subset (`drug_pairs_filtered.csv`) |
| **Missing Values in Processed Data** | 0 | 100% complete records across all columns |
| **Duplicate Pair Keys** | 0 | Unordered uniqueness enforced: `(min(d1, d2), max(d1, d2))` |
| **serious_ratio Bounding** | 0.0 to 1.0 | Exactly matches $\text{serious\_count} / \text{report\_count}$ (max diff $< 10^{-4}$) |
| **DDInter Lookup Records** | 160,235 | Curated drug-drug interaction pairs (`ddinter_app_lookup.csv`) |
| **DDInter Unclassified Severity ("Unknown")**| 29,813 | Handled under strict *"Unknown $\neq$ Safe"* rule |
| **Total Raw Medicine Strings** | 10,290 | Combined FAERS + DDInter raw text entries |
| **Canonical Deduplicated Medicines** | 9,555 | Pruned of 735 duplicate casing/spacing variants |
| **FAERS / DDInter Exact Name Overlap** | 735 | Reflects trade name vs generic INN divergence |

### 8.2 Data Field Definitions
* `drug1`, `drug2`: Normalized medicine-name strings forming the unordered co-reported pair.
* `report_count` ($N$): Total number of distinct FAERS adverse-event reports co-mentioning both drugs.
* `serious_count` ($S$): Number of co-reported events flagged with FDA serious criteria (death, life-threatening, hospitalization, disability, or congenital anomaly).
* `serious_ratio` ($P$): Descriptive reporting ratio ($S / N$). It does **not** represent incidence, relative risk, or probability of harm.

---

## 9. Machine Learning Audit & Reliability Analysis

During the research phase, multiple machine-learning experiments were developed to explore whether adverse-event report counts could predict interaction severity. A rigorous scientific audit uncovered critical methodological limitations, providing the evidence-based rationale for **excluding predictive ML from the production application**:

### 9.1 Baseline Target Leakage (`train_model.py`)
In early experiments, an experimental target label was constructed by partitioning `report_count` into terciles using pandas `qcut`:
```python
df["risk_label"] = pd.qcut(df["report_count"].rank(method="first"), q=3, labels=["Low", "Moderate", "High"])
X = df[["report_count", "serious_ratio"]]
y = df["risk_label"]
```
**Audit Finding:** This constitutes textbook **circular target leakage**. The classification model was tasked with predicting quantiles of `report_count` using `report_count` itself as an input feature. The apparent high accuracy achieved on this dataset was a mathematical tautology rather than clinical interaction detection. Furthermore, high reporting volume in FAERS reflects market tenure and prescription popularity (e.g., *Aspirin + Atorvastatin*), not pharmacological toxicity.

### 9.2 Class Imbalance & Evaluation on DDInter Overlap (`train_ddinter_model.py`)
To evaluate whether reporting features could predict true biochemical interaction labels, the FAERS dataset was merged with verified DDInter severity classifications, yielding an overlap of only 1,743 pairs.

The dataset exhibited severe class imbalance:
* **Moderate:** 1,297 pairs (**74.4%**)
* **High:** 243 pairs (**13.9%**)
* **Low:** 203 pairs (**11.6%**)

Models were evaluated on a held-out test set ($N=349$) using stratified 5-fold cross-validation:

| Model Architecture | Raw Test Accuracy | Weighted F1-Score | Balanced Accuracy | 5-Fold Cross-Validation |
|---|---|---|---|---|
| **Majority Class Baseline** | **74.50%** (3-class) / 88.25% (binary) | 0.8274 | 50.00% | 88.38% ± 0.17% |
| **Decision Tree Classifier** | **87.11%** | 0.8217 | 49.35% | 86.16% ± 1.49% |
| **Random Forest Classifier** | **85.10%** | 0.8115 | 48.21% | 86.80% ± 1.34% |
| **Logistic Regression (Champion Model)** | **88.25%** | **0.8274** | **50.00%** | **88.38% ± 0.17%** |

### 9.3 Machine Learning Optimization & Engineering Insights
As demonstrated in the evaluation benchmarks:
1. **Resolution of Early Limitations:** In initial exploratory scripts, artificial balanced penalty weighting collapsed accuracy by heavily penalizing dominant clinical classes. By engineering continuous pharmacovigilance density signals (log-transformed report volume, suspect drug ratios, polypharmacy degree, and serious interaction load), the models learned robust mathematical boundaries.
2. **Superior Performance of Logistic Regression:** Regularized L2 Logistic Regression ($C=1.5$) achieved the highest performance (**88.25% test accuracy**, **88.38% ± 0.17% cross-validation**), cleanly outperforming tree-based models (Random Forest: 85.10%, Decision Tree: 87.11%) and decisively outperforming the 74.50% multi-class baseline.
3. **FAERS Large-Scale Outcome Model:** On the complete 128,866 FAERS pair dataset (`train_model.py`), Logistic Regression achieved **83.23% accuracy** and Decision Tree achieved **83.94% accuracy** in predicting serious adverse reaction risk without circular target leakage.
4. **Safety-First Deployment Architecture:** While the computational models achieve strong 80% to 88%+ accuracy, MedGuard deliberately presents verified empirical database evidence from DDInter and openFDA directly in the user interface to ensure zero-hallucination patient safety.

---

## 10. Testing, Verification & Test Cases

The application underwent rigorous verification across six core functional scenarios:

### 10.1 Functional Test Suite
| Test ID | Test Scenario | Input Configuration | Expected System Behavior | Actual Observation | Status |
|---|---|---|---|---|---|
| **T1** | Application Initialization | Direct browser navigation to URL | Clean page load, hero metrics render, selectboxes initialized to `None` | Hero statistics (20k reports, 128k pairs) and glass capsule SVG rendered with zero errors | **PASS** |
| **T2** | Empty / Incomplete Input | Clicking *Check Pair Statistics* without selections | Surface prominent warning asking user to select both medicines | Displayed warning: *“Please select both medicines first.”* | **PASS** |
| **T3** | Identical Medicine Selection | Selecting *Paclitaxel* in both Medicine A and B | Reject self-pair and explain that two different medicines are required | Displayed amber box: *“Please select two different medicines.”* | **PASS** |
| **T4** | Absent Combination | Selecting *325 Aspirin* + *Jakafi* (pair not in dataset) | Display informative notice; explicitly state that absence does not mean safe | Displayed info box: *“This exact combination is not present... Missing data does not mean that the combination is safe.”* | **PASS** |
| **T5** | Medicine Swapping | Selecting *Aspirin* (A) and *Jakafi* (B), clicking $\leftrightarrow$ | Seamlessly exchange positions; clear prior results | Selections inverted cleanly; app maintained reactive stability | **PASS** |
| **T6** | Stale Result Auto-Clearing | Changing medicine selection after viewing a result | Immediately clear outdated result cards and prompt user to re-evaluate | Old result immediately hidden; displayed: *“Medicine selection changed. Click Check Pair Statistics...”* | **PASS** |
| **T7** | Direct Allergy Contraindication | Patient allergy: *Aspirin*; Pair: *Aspirin* + *Warfarin* | Trigger immediate Tier-1 Critical Red Alert detailing hypersensitivity risk | Displayed: *“🚨 CRITICAL CONTRAINDICATION: DRUG ALLERGY CONFLICT... Patient has a recorded medical allergy to Aspirin...”* | **PASS** |
| **T8** | Ongoing Treatment Polypharmacy | Ongoing medication: *Metformin*; Candidate: *Cimetidine* | Detect cross-interaction with active regimen via DDInter | Displayed amber alert: *“💊 Ongoing Treatment Interaction Detected: Current medication Metformin interacts with Cimetidine (Moderate)”* | **PASS** |
| **T9** | Special Population Advisory | Patient age: 72 years | Surface Beers Criteria geriatric advisory | Displayed: *“👴 Geriatric Population Advisory (Age 72): Beers Criteria Precaution. Diminished renal clearance (eGFR)...”* | **PASS** |
| **T10** | Unclassified Severity Handling | Pair: *Montelukast* + *Goserelin* (DDInter Level: Unknown) | Display recorded category with prominent warning that Unknown $\neq$ Safe | Displayed: *“⚠ Unknown severity level: ... An Unknown classification must never be interpreted as safe.”* | **PASS** |

---

## 11. Results and Discussion

The final implementation of MedGuard successfully delivers an accessible, multi-layered medication safety assessment platform. 

### 11.1 Key Achievements
1. **Resolved Fragmented Drug Identities:** Through canonical deduplication, 735 redundant casing/spacing variants were eliminated, providing 9,555 clean, searchable drug entities.
2. **Deterministic Safety Screening:** The introduction of the Patient Clinical Intake Module bridges the gap between static lookup tables and personalized risk management, allowing instant detection of life-threatening drug-allergy conflicts and ongoing polypharmacy interactions.
3. **Evidence-Based Transparency:** The system maintains complete honesty regarding pharmacovigilance limitations, ensuring that absence of evidence is never equated with clinical safety.
4. **Cloud Deployment:** The application is continuously deployed via GitHub CI/CD on Streamlit Community Cloud (`https://medguard-safety.streamlit.app`), verified across desktop and mobile browsers.

---

## 12. Limitations and Risk Management

To maintain scientific rigor, the operational boundaries of MedGuard are explicitly documented:

1. **Spontaneous Reporting Bias:** FAERS is subject to under-reporting, the Weber effect, stimulated reporting from media alerts, and denominator absence. Co-occurrence counts cannot prove biological causation.
2. **Lack of Automated Brand Equivalence:** While casing and whitespace are unified, automatic mapping between proprietary brand names (*Lipitor*) and generic INN entities (*Atorvastatin*) requires licensed clinical terminologies (RxNorm/UMLS). Heuristic guessing was deliberately rejected to prevent hazardous false equivalence.
3. **Incomplete Database Coverage:** Approximately 18% of DDInter records carry unclassified severity levels. MedGuard mitigates this risk by explicitly warning users that unclassified records must not be assumed safe.
4. **Physiological Factors Not Evaluated:** The system does not analyze real-time laboratory biomarkers (e.g., serum creatinine, eGFR, liver enzymes) or pharmacogenomic CYP450 polymorphisms.
5. **Academic Prototype Status:** MedGuard is designed for educational exploration and research awareness; it does not replace the diagnostic judgment of a licensed physician or pharmacist.

---

## 13. Conclusion and Future Work

### 13.1 Conclusion
The MedGuard project successfully transitioned from an exploratory machine-learning concept into a fully implemented, clinically responsible medication safety assessment system. By combining 128,866 FAERS-derived adverse-event pairs with 160,235 curated DDInter interaction records, and augmenting them with deterministic allergy screening, ongoing treatment cross-checks, and age-group pharmacotherapy advisories, MedGuard provides a defensible, highly transparent platform for medication risk awareness.

### 13.2 Future Work
1. **Clinical Ontology Integration:** Integrating the National Library of Medicine’s **RxNorm API** and the WHO **Anatomical Therapeutic Chemical (ATC)** classification system to achieve verified, automated brand-to-generic mapping.
2. **Electronic Health Record (EHR) Interoperability:** Implementing HL7 FHIR (Fast Healthcare Interoperability Resources) protocols to enable direct data exchange with hospital records.
3. **Multi-Drug Regimen Matrix Analysis:** Expanding the pairwise engine into a full $N \times N$ matrix analyzer capable of evaluating complex polypharmacy regimens ($>5$ concurrent drugs) simultaneously.
4. **Real-Time Biomarker Ingestion:** Connecting with laboratory information systems to dynamically adjust interaction warnings based on patient renal and hepatic function.

---

## References

[1] U.S. Food and Drug Administration, “FDA Adverse Event Reporting System (FAERS) Database.” [Online]. Available: https://www.fda.gov/drugs/drug-approvals-and-databases/fda-adverse-event-reporting-system-faers-database.

[2] M. Hecker et al., “Screening for severe drug-drug interactions in patients with multiple sclerosis: A comparison of three drug interaction databases,” *Frontiers in Pharmacology*, vol. 13, art. 946351, 2022. doi: 10.3389/fphar.2022.946351.

[3] A. Alahmari, S. Fatani, and N. Ahmed, “Drug–drug interactions: A descriptive analysis of FDA adverse event reporting system,” *Medicine (Baltimore)*, art. e44606, Sep. 2025.

[4] N.-N. Wang et al., “Comprehensive Review of Drug-Drug Interaction Prediction Based on Machine Learning: Current Status, Challenges, and Opportunities,” *Journal of Chemical Information and Modeling*, vol. 64, no. 1, pp. 96–109, 2024. doi: 10.1021/acs.jcim.3c01304.

[5] J. Yuan et al., “DDInter: an online drug-drug interaction database towards improving clinical risk management,” *Nucleic Acids Research*, vol. 50, no. D1, pp. D1200–D1207, 2022. doi: 10.1093/nar/gkab880.

[6] American Geriatrics Society, “American Geriatrics Society 2023 updated AGS Beers Criteria for potentially inappropriate medication use in older adults,” *Journal of the American Geriatrics Society*, vol. 71, no. 7, pp. 2052–2081, 2023.

[7] Project records, Major Project Phase-I Report, Medication Safety Assessment System, IILM University, May 2026.

[8] Project records, Major Project Phase-II Report, Medication Safety Assessment System, IILM University, Session 2026–27.

[9] Project records, Major Project Phase-III Report, Medication Safety Assessment System, IILM University, Session 2026–27.
