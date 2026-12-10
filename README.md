# 🤖 AI-Powered SQL Analytics Assistant

An intelligent Natural Language to SQL (NL2SQL) analytics application that enables users to interact with relational databases using everyday business questions.

The application combines local Large Language Models (LLMs), secure SQL generation and execution, automated data visualization, and data-grounded business insights into a unified analytics workspace.

Built using Python, Streamlit, SQLite, Ollama, SQLGlot, Pandas, and Plotly.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive_Charts-3F4F75)
![SQLGlot](https://img.shields.io/badge/SQLGlot-SQL_Validation-blue)
![Status](https://img.shields.io/badge/Status-Completed-green)

---

## 📌 Project Overview

Traditional database analytics requires users to understand SQL, database schemas, table relationships, and analytical functions.

This creates a technical barrier for business users who need quick access to data-driven answers.

The AI-Powered SQL Analytics Assistant addresses this challenge by allowing users to:

- Ask business questions in natural language.
- Automatically generate SQL queries.
- Validate queries before execution.
- Securely retrieve data from relational databases.
- Generate interactive visualizations.
- Discover verified numerical findings.
- Receive AI-assisted investigation recommendations.
- Export analytical results for further reporting.

The application uses locally hosted language models through Ollama, eliminating the requirement for paid external LLM APIs.

---

## 🎯 Project Objectives

- Bridge the gap between business questions and database analytics.
- Enable conversational interaction with relational databases.
- Implement schema-grounded SQL generation.
- Prevent unauthorized and destructive SQL operations.
- Support multi-table analytical queries.
- Automate visualization and descriptive analysis.
- Reduce AI hallucinations through deterministic calculations.
- Evaluate AI-generated SQL using known analytical outcomes.

---

## ✨ Key Features

### 1. Dynamic Database Management

- CSV dataset upload and import.
- Automatic SQLite table creation.
- Support for multiple datasets and tables.
- CSV encoding fallback.
- Database table exploration.
- Record count and column metadata.
- Interactive data preview.

### 2. Database Schema Extraction

- Automatic table and column discovery.
- SQL data type identification.
- Primary key metadata extraction.
- Foreign key relationship discovery.
- LLM-ready schema context generation.
- Downloadable JSON schema metadata.

### 3. Natural Language to SQL Generation

- Local LLM-powered SQL generation.
- Schema-aware query generation.
- Structured AI responses.
- SQL query explanations.
- Unsupported question handling.
- Clarification handling for ambiguous requests.
- Downloadable generated SQL.

### 4. SQL Security and Guardrails

- SQLGlot-based SQL parsing.
- Read-only query restrictions.
- Table and column validation.
- SQLite authorizer-based access control.
- SQL function allowlisting.
- Destructive operation blocking.
- Multiple-statement restrictions.
- Query execution timeout mechanism.
- Maximum result-size enforcement.
- Independent SQL Security Testing Lab.

### 5. Secure Query Execution

- Fresh validation before execution.
- Read-only SQLite connections.
- User-controlled query execution.
- Execution-time measurement.
- Pandas DataFrame result processing.
- Empty result handling.
- Database error handling.
- CSV result export.

### 6. Automatic Data Visualization

- Automatic chart recommendations.
- KPI cards.
- Interactive bar charts.
- Time-series line charts.
- Scatter plots.
- Histograms.
- Dynamic chart and axis selection.
- Result-aware visualization.

### 7. AI-Assisted Business Insights

- Deterministic numerical findings.
- Highest and lowest metric identification.
- Group-wise comparisons.
- Numerical range analysis.
- AI-assisted investigation recommendations.
- Approved recommendation validation.
- Deterministic fallback when AI is unavailable.
- Result fingerprinting to prevent stale insights.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User Business Question] --> B[Database Schema Context]
    B --> C[Local Ollama LLM]
    C --> D[SQL Generation]
    D --> E[SQL Security Validator]
    E --> F{Validation Passed?}
    F -->|No| G[Block Query and Display Error]
    F -->|Yes| H[User Reviews SQL]
    H --> I[Execution-Time Revalidation]
    I --> J[Secure Read-Only SQLite Execution]
    J --> K[Pandas DataFrame]
    K --> L[Interactive Result Table]
    K --> M[Automatic Visualization]
    K --> N[Verified Numerical Findings]
    N --> O[AI-Assisted Recommendations]
    O --> P[Recommendation Validation]
    P --> Q[Business Insights]
    K --> R[CSV Export]
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application |
| SQLite | Relational database management |
| Pandas | Data processing and analysis |
| Ollama | Local LLM inference |
| Qwen 3.5 4B | Base language model |
| SQLGlot | SQL parsing and validation |
| Plotly | Interactive data visualization |
| JSON | Structured AI responses and schema context |
| Hashlib | Result fingerprinting |

---

## 🧠 AI Model Configuration

The application uses locally hosted language models through Ollama.

| Component | Model / Technology |
|---|---|
| SQL Generation | Custom `sql-assistant` model |
| Base LLM | `qwen3.5:4b` |
| Business Recommendations | `qwen3.5:4b` |
| Numerical Calculations | Python and Pandas |
| SQL Validation | SQLGlot and SQLite Authorizer |

The custom SQL assistant is configured using an Ollama Modelfile to improve task-specific SQL generation.

This configuration represents prompt-based model customization rather than model fine-tuning.

### Benefits of Local LLM Inference

- No paid external LLM API required.
- Local model execution.
- Reduced dependency on cloud inference services.
- Customizable model instructions.
- Greater control over the inference environment.

---

## 📂 Project Structure

```text
AI-SQL-Analytics-Assistant/
│
├── app.py
├── requirements.txt
├── Modelfile
├── README.md
├── .gitignore
│
├── data/
│
├── database/
│   └── analytics.db
│
├── modules/
│   ├── __init__.py
│   ├── database_manager.py
│   ├── schema_manager.py
│   ├── sql_generator.py
│   ├── sql_validator.py
│   ├── query_executor.py
│   ├── visualization.py
│   └── business_insights.py
│
└── screenshots/
```

The database is generated locally through dataset import. The
screenshots directory is used for application demonstration images.

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later recommended
- Ollama installed locally
- Git
- Sufficient system memory for local LLM inference

A dedicated GPU is recommended for faster inference but is not
strictly required.

### Step 1: Clone the Repository

```bash
git clone https://github.com/thepranaygaur/AI-SQL-Analytics-Assistant.git
cd AI-SQL-Analytics-Assistant
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```bash
venv\Scripts\activate
```

Activate on Linux or macOS:

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Ollama

Download and install Ollama from:

https://ollama.com/

Ensure the Ollama service is running.

### Step 5: Download the Base Model

```bash
ollama pull qwen3.5:4b
```

### Step 6: Create the Custom SQL Assistant

Run the following command from the project directory:

```bash
ollama create sql-assistant -f Modelfile
```

Verify the installed models:

```bash
ollama list
```

### Step 7: Launch the Application

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

---

## 🚀 How to Use

1. Launch the Streamlit application.
2. Upload a CSV dataset from the sidebar.
3. Provide a suitable database table name.
4. Import the dataset into SQLite.
5. Explore the available tables and schema metadata.
6. Enter a business question in natural language.
7. Click **Generate & Validate SQL**.
8. Review the generated SQL and security validation.
9. Click **Execute SQL Query**.
10. Explore the results and automatic visualizations.
11. Generate AI-assisted business recommendations.
12. Download the results as a CSV file.

---

## 💬 Example Business Questions

### HR Analytics

- How many employees are there in the company?
- What is the overall employee attrition rate?
- Which department has the highest attrition rate?
- Show employee count by department.
- Compare average monthly income by attrition status.
- Show the top five job roles by average monthly income.

### Customer Analytics

- What is the overall customer churn rate?
- Count customers grouped by churn status.
- Calculate churn rate separately for each contract type.
- Compare customer retention across contract categories.

### Sales Analytics

- Calculate total sales and total profit.
- Calculate overall profit margin.
- Show total sales by product category.
- Identify the highest-performing customer segments.
- Analyze sales trends over time.

### Multi-Table Analytics

- Join customer and order tables using customer ID.
- Calculate total sales by customer region.
- Identify customers who have never placed an order.
- Rank customers by total sales using window functions.
- Include customers without orders using a LEFT JOIN.

Actual query availability depends on the imported database schema
and configured model context capacity.

---

## 📊 Example Analytical Output

### Business Question

> Calculate the overall employee attrition rate as a percentage.

### Generated SQL

```sql
SELECT
    ROUND(
        100.0 * SUM(
            CASE
                WHEN Attrition = 'Yes' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS attrition_rate
FROM employees;
```

### Result

| Metric | Value |
|---|---:|
| Total Employees | 1,470 |
| Employees with Attrition | 237 |
| Employees without Attrition | 1,233 |
| Overall Attrition Rate | 16.12% |

### Example Verified Findings

- The overall employee attrition rate is approximately 16.12%.
- The dataset contains 237 employees with recorded attrition.
- Department-level analysis can help identify differences in
  observed attrition rates.

### Example Recommended Investigation

- Compare attrition across relevant employee segments.
- Verify group sizes and metric denominators.
- Investigate variables associated with observed differences.

Recommendations are investigation suggestions and do not establish
causal relationships.

---

## 📈 Automatic Visualization Engine

The application recommends visualizations based on the structure
and data types of returned SQL results.

| Result Structure | Recommended Visualization |
|---|---|
| Single-row numerical result | KPI cards |
| Categorical dimension and numerical metric | Bar chart |
| Date and numerical metric | Line chart |
| Multiple numerical variables | Scatter plot |
| Single numerical variable | Histogram |
| Text-only result | Data table |
| Empty result | Informational message |

Users can interactively change chart types and select relevant
dimensions and metrics.

Visualizations represent the returned SQL results and may not
represent the entire database when result limits are applied.

---

## 🛡️ SQL Security Architecture

AI-generated SQL is treated as untrusted input.

Before execution, queries pass through multiple security layers.

| Security Layer | Purpose |
|---|---|
| SQL Parsing | Analyze query structure |
| Read-Only Validation | Restrict modification operations |
| Schema Validation | Verify table and column references |
| Function Allowlist | Restrict unauthorized SQL functions |
| SQLite Authorizer | Enforce database operation permissions |
| Read-Only Connection | Prevent database modification through query execution |
| Execution-Time Revalidation | Apply fresh checks before execution |
| Progress Handler | Interrupt long-running SQL operations |
| Result Limit | Restrict returned result size |

### Blocked Operations

The validator is designed to reject unauthorized operations such as:

- DELETE
- DROP
- UPDATE
- INSERT
- ALTER
- CREATE
- ATTACH
- Unauthorized database functions
- Unauthorized table access

### SQL Security Testing Lab

The application includes an independent testing workspace for
validating SQL queries without calling the AI model or executing
the submitted query.

This enables security regression testing and false-positive analysis.

These controls are intended for a local portfolio application and
are not a substitute for a production security audit.

---

## 🔍 Hallucination Reduction Strategy

The application separates numerical calculations from AI-assisted
recommendations.

### Deterministic Analysis

Python and Pandas calculate:

- Returned record counts.
- Numerical KPI values.
- Highest and lowest metric values.
- Group-wise differences.
- Numerical ranges.
- Result completeness warnings.

### AI-Assisted Recommendations

The language model selects relevant investigation recommendations
from a predefined approved collection.

The application validates the selected recommendation identifiers
before displaying them.

If the model is unavailable or returns an invalid response,
deterministic fallback recommendations are displayed.

This approach reduces the risk of fabricated numerical findings,
although it does not eliminate semantic errors in AI-generated SQL.

---

## 🧪 Testing and Evaluation

The application was evaluated through manual functional testing,
security regression testing, and multi-dataset analytical scenarios.

### Datasets

| Dataset | Records | Purpose |
|---|---:|---|
| IBM HR Attrition | 1,470 | HR analytics |
| Telco Customer Churn | 7,043 | Customer analytics |
| Synthetic Customers | 4 | Relationship analysis |
| Synthetic Orders | 6 | JOINs and time-series analysis |
| Superstore | 9,994 | Sales analytics |

The Superstore dataset was successfully imported after implementing
CSV encoding fallback. Its analytical tests remained blocked by the
combined database schema context limit.

### Evaluation Results

| Evaluation Category | Result |
|---|---|
| SQL Security Validation | 14/14 passed |
| Security Bug-Fix Regression | 6/6 passed |
| HR Analytics | 4/4 passed |
| Customer Analytics | 3/4 passed on first attempt |
| Multi-Table and Time-Series Analytics | 6/6 passed |
| Security and Reliability | 6/6 passed |
| Superstore Analytics | 5 tests blocked by context limit |

### Final Evaluation Summary

| Metric | Result |
|---|---:|
| Planned Final Evaluation Tests | 25 |
| Executable Tests | 20 |
| First-Attempt Passed Tests | 19 |
| First-Attempt Failed Tests | 1 |
| Context-Limited Tests | 5 |
| First-Attempt Pass Rate on Executable Tests | 95% |
| Successful Executable Tests After Prompt Refinement | 20/20 |

The failed customer churn test initially returned an overall churn
rate instead of contract-level churn rates.

Refining the natural language prompt to explicitly specify the
grouping requirement produced the expected result.

These results represent manual testing on selected analytical
scenarios and should not be interpreted as universal model accuracy.

### Evaluation Criteria

- SQL syntax correctness.
- Schema grounding.
- Query execution accuracy.
- Semantic correctness.
- Numerical result accuracy.
- Security compliance.
- Multi-table query handling.
- Visualization suitability.
- Application reliability.

---

## 💼 Business Use Cases

### Human Resources

- Employee attrition monitoring.
- Department-level workforce analysis.
- Compensation analysis.
- Employee segmentation.

### Customer Analytics

- Customer churn analysis.
- Contract-level retention analysis.
- Customer segmentation.
- Customer behavior exploration.

### Sales and Operations

- Revenue and profitability analysis.
- Customer performance analysis.
- Sales trend monitoring.
- Operational KPI reporting.

### Self-Service Business Intelligence

- Natural language database exploration.
- Rapid ad hoc analysis.
- Automated chart generation.
- Business investigation support.
- Reduced dependence on manual SQL writing.

---

## 📸 Application Screenshots

### Database Explorer

![Database Explorer](screenshots/database_explorer.png)

### Natural Language to SQL Generation

![SQL Generation](screenshots/sql_generation.png)

### SQL Security Validation

![SQL Validation](screenshots/sql_validation.png)

### Secure Query Execution

![Query Results](screenshots/query_results.png)

### Automatic Data Visualization

![Data Visualization](screenshots/visualization.png)

### AI-Assisted Business Insights

![Business Insights](screenshots/business_insights.png)

### SQL Security Testing Lab

![Security Testing Lab](screenshots/security_testing.png)

---

## ⚠️ Known Limitations

- Large combined database schemas can exceed the configured
  local LLM context capacity.
- AI-generated SQL may contain semantic errors even when it
  passes syntax and security validation.
- Ambiguous business questions may require prompt refinement.
- Automatically imported CSV tables may not contain explicit
  primary key or foreign key constraints.
- Automatic chart selection uses heuristic-based column detection.
- Query results are restricted by configured result-size limits.
- Local inference speed depends on available hardware.
- AI recommendations are selected from a predefined collection.
- The application currently targets SQLite and local usage.
- Execution safeguards have not undergone a production-grade
  security audit.

---

## 🔮 Future Enhancements

- Intelligent schema selection and schema pruning.
- Larger database schema support.
- Automatic relationship discovery.
- Improved semantic SQL validation.
- Controlled SQL error correction and retry mechanisms.
- PostgreSQL and MySQL integration.
- Conversational follow-up questions.
- Query history and saved analytical reports.
- Automated PDF report generation.
- RAG-based business context integration.
- User authentication and role-based access control.
- Automated evaluation and regression testing.
- Cloud deployment with a compatible inference backend.

---

## 📚 Key Learning Outcomes

This project demonstrates practical implementation of:

- Natural Language Processing for database analytics.
- Local Large Language Model integration.
- Prompt engineering.
- Natural Language to SQL generation.
- Relational database management.
- SQL security and validation.
- Schema-aware AI applications.
- Multi-table SQL analytics.
- Interactive business intelligence.
- Deterministic analytical processing.
- AI hallucination reduction.
- AI evaluation and regression testing.
- Modular Python application development.

---

## 👨‍💻 Author

**Pranay Gaur**

Data Analytics | Business Intelligence | AI-Powered Analytics

Skills:

SQL | Python | Excel | Power BI | Data Engineering |
Generative AI | LLM Integration | AI Automation

GitHub: https://github.com/thepranaygaur

---

## 📌 Disclaimer

This project was developed for educational, analytical, and portfolio
purposes.

AI-generated SQL and analytical recommendations should be reviewed
before being used for business-critical decisions.

---

## ⭐ Support

If you find this project useful, consider starring the repository
and sharing feedback.

Built with Python, SQL, Business Intelligence, and Generative AI.