# Quick-Commerce Stockout Prediction and Replenishment Control Tower

An end-to-end machine-learning decision-support prototype for predicting SKU-level stockout risk across quick-commerce dark stores and converting predictions into replenishment and stakeholder actions.

## Live Dashboard

[Open the Streamlit Control Tower](https://quick-commerce-stockout-prediction-aqbczhnlu2wybhopbgllzz.streamlit.app)

> This is a learning prototype built with synthetic data. Dashboard exposure values are model-based estimates, not realised company savings.

## Business Problem

Quick-commerce businesses must maintain high product availability without creating excess inventory, expiry, wastage or unnecessary working-capital investment. A stockout can cause lost sales, order substitution, cancellation and poor customer experience.

This project addresses three operational questions:

1. Which SKU-dark-store combinations are likely to face a stockout?
2. How much inventory should be replenished?
3. Which cases should managers prioritise based on probability and financial exposure?

## Solution Overview

The prototype:

- Uses SQL-style structured operational data at SKU-store-day level.
- Uses Python and Pandas for cleaning, EDA and feature engineering.
- Uses Logistic Regression to estimate stockout probability.
- Converts probabilities into High, Medium and Low risk levels.
- Calculates lead-time demand, required inventory and replenishment quantity.
- Estimates potential revenue and contribution-margin exposure.
- Provides actions for inventory planning, procurement, dark-store operations and finance.
- Displays results through an interactive Streamlit control tower.

## Decision Flow

```text
Order, inventory and supplier data
                |
                v
        SQL data layer
                |
                v
   Python preprocessing and EDA
                |
                v
 Logistic Regression probability
                |
                v
  High / Medium / Low risk level
                |
                v
Replenishment and financial priority
                |
                v
 Streamlit management dashboard
```

## Dataset

The synthetic dataset contains:

- 5,760 observations
- 180 days
- 4 dark stores
- 8 SKUs
- 19 original variables

One observation represents one SKU at one dark store on one day.

Key variables include:

- Inventory on hand and inbound units
- Safety stock and baseline demand forecast
- Supplier lead time and reliability
- Promotion, weekend and rain indicators
- Selling price and contribution-margin percentage
- Stockout outcome and exposure fields

## Methodology

### 1. Data validation

- Checked shape, data types and date range.
- Checked missing values and duplicate records.
- Examined stockout-class distribution.

### 2. Exploratory analysis

- Compared stockout rates across dark stores and SKUs.
- Analysed promotion, weekend and rain patterns.
- Examined supplier reliability and lead-time relationships.
- Compared inventory conditions for stockout and non-stockout cases.

### 3. Feature engineering

The following operational features were created:

```text
Inventory Position = Inventory on Hand + Inbound Units

Forecast Gap = Baseline Forecast - Inventory Position

Inventory Coverage = Inventory Position / Baseline Forecast

Lead-Time Demand = Baseline Forecast x Lead Time

Required Inventory = Lead-Time Demand + Safety Stock

Recommended Replenishment = max(0, Required Inventory - Inventory Position)
```

### 4. Model development

- Framed the target as binary classification: stockout or no stockout.
- Used a chronological train-test split for out-of-time evaluation.
- Applied scaling to numeric variables and one-hot encoding to categorical variables.
- Used class-weighted Logistic Regression as an interpretable baseline model.
- Evaluated accuracy, precision, recall, F1-score, ROC-AUC and the confusion matrix.
- Tested multiple thresholds to balance missed stockouts and false alerts.

### 5. Leakage control

Actual demand, lost units and realised exposure variables were excluded from prediction because they would only be known after the stockout event. This prevents target leakage and unrealistic evaluation results.

## Dashboard Outputs

The deployed dashboard provides:

- Executive KPI cards
- Dark-store, SKU and risk-level filters
- Predicted risk distribution
- High-risk cases by dark store
- Potential financial exposure by SKU
- Priority replenishment actions
- Supplier escalation guidance
- Promotion-management policies
- Downloadable filtered recommendations

Current dashboard scenario:

| KPI | Value |
|---|---:|
| Analysed cases | 1,152 |
| High-risk cases | 304 |
| Immediate actions | 303 |
| Recommended replenishment | 26,241 units |
| Potential revenue exposure | INR 290,177 |
| Potential margin exposure | INR 56,553 |

These values describe the synthetic test scenario and should not be presented as achieved company impact.

## Stakeholder Decision Policies

| Risk level | Operational response |
|---|---|
| High | Immediate inventory review, replenishment decision and supplier confirmation |
| Medium | Daily monitoring and inbound-supply verification |
| Low | Routine monitoring under normal replenishment policy |

Recommendations remain subject to MOQ, pack size, shelf capacity, expiry risk, working-capital limits and planner approval.

## Technology Stack

- Python
- Pandas and NumPy
- Scikit-learn
- Logistic Regression
- SQL / SQLite
- Streamlit
- Plotly
- GitHub

## Repository Structure

```text
quick-commerce-stockout-prediction/
|-- app.py
|-- stakeholder_action_dashboard.csv
|-- requirements.txt
|-- README.md
```

## Run Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

## Limitations

- The dataset is synthetic and does not represent a specific company.
- Several model inputs have strong mathematical relationships, which can produce highly confident probabilities.
- Financial exposure represents potential exposure, not confirmed loss or savings.
- The replenishment formula does not yet enforce MOQ, case-pack size, shelf capacity or expiry constraints.
- Production use would require real out-of-time validation, probability calibration, data-quality monitoring and model-drift controls.

## Future Improvements

- Train and validate the model on real order, inventory and supplier data.
- Compare Logistic Regression with Random Forest and XGBoost.
- Add probability calibration and drift monitoring.
- Include MOQ, case-pack, shelf-capacity and expiry constraints.
- Add forecast models at SKU-store-day level.
- Connect the dashboard to a live SQL database or ERP system.
- Record planner overrides and recommendation-adoption rates.

## Interview Explanation

### 60-second version

I developed an ML-based stockout prediction and replenishment decision-support system for quick-commerce dark stores. I structured SKU-store-day data using SQL, performed data preparation and feature engineering in Python, and used Logistic Regression to estimate stockout probability. I selected Logistic Regression as an interpretable baseline and used a chronological split to avoid future-data leakage. I converted the predictions into High, Medium and Low risk levels, calculated lead-time-based replenishment quantities and ranked cases using potential revenue and margin exposure. Finally, I deployed the results through a Streamlit control-tower dashboard for inventory planners, procurement, store managers and finance. The current version is a proof-of-concept using synthetic data, so I treat its outputs as validation results rather than realised business impact.

### STAR version

**Situation:** Quick-commerce dark stores must maintain high availability while controlling excess inventory, wastage and working capital.

**Task:** Build a decision-support prototype that predicts stockout risk and converts the prediction into an operational replenishment action.

**Action:** I created a synthetic SKU-store-day dataset, conducted EDA, engineered inventory-position and forecast-gap variables, trained a class-weighted Logistic Regression model using a chronological split, evaluated it using multiple classification metrics, tested decision thresholds and built replenishment and financial-prioritisation logic. I then presented the recommendations in a deployed Streamlit dashboard.

**Result:** The prototype produced probability-based risk categories, prioritised replenishment actions and quantified potential revenue and margin exposure across the test scenario. It demonstrates how an operations team could move from retrospective reporting to proactive exception management.

## Responsible Use

The model supports managerial decisions; it does not automatically place purchase orders. Human review, access control, audit trails, performance monitoring and documented overrides are required before any production implementation.

