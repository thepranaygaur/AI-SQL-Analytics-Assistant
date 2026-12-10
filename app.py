
import json
import time

import pandas as pd
import streamlit as st

from modules.database_manager import (
    import_csv_to_database,
    get_tables,
    preview_table
)

from modules.schema_manager import (
    get_table_schema,
    generate_schema_context
)

from modules.sql_generator import generate_sql

from modules.sql_validator import (
    validate_sql,
    MAX_RESULT_ROWS,
    QUERY_TIMEOUT
)

import hashlib

from modules.visualization import (
    render_visualizations
)

from modules.business_insights import (
    build_verified_findings,
    generate_business_insights
)

from modules.query_executor import execute_query


st.set_page_config(
    page_title="AI SQL Analytics Assistant",
    page_icon="🤖",
    layout="wide"
)


# -----------------------------------------
# Session State
# -----------------------------------------

STATE_KEYS = [
    "sql_result",
    "schema_context",
    "manual_validation",
    "query_result",
    "business_insights"
]

for key in STATE_KEYS:

    if key not in st.session_state:

        st.session_state[key] = None


def clear_results():

    for key in STATE_KEYS:

        st.session_state[key] = None


# -----------------------------------------
# Validation Display
# -----------------------------------------

def display_validation(validation, prefix):

    if not validation["valid"]:

        st.error(
            "SQL Security Validation Failed"
        )

        st.write(validation["message"])

        return

    st.success(
        "SQL Security Validation Passed"
    )

    st.write(validation["message"])

    st.write(
        "**Referenced tables:** "
        + ", ".join(validation["tables"])
    )

    st.write(
        f"**Maximum result rows:** "
        f"{validation['row_limit']:,}"
    )

    with st.expander("View Validated SQL"):

        st.code(
            validation["sql"],
            language="sql"
        )

        st.download_button(
            "Download Validated SQL",
            data=validation["sql"],
            file_name="validated_query.sql",
            mime="text/plain",
            key=f"{prefix}_validated_download"
        )


# -----------------------------------------
# Query Result Display
# -----------------------------------------


def display_query_result(result):

    st.divider()

    st.subheader("📊 Query Results")

    if not result["success"]:

        st.error(result["message"])

        return

    st.success(result["message"])

    df = result["data"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Returned Rows",
        f"{result['row_count']:,}"
    )

    col2.metric(
        "Result Columns",
        result["column_count"]
    )

    col3.metric(
        "Execution Time",
        f"{result['execution_time']:.4f} sec"
    )

    if result["row_limit_reached"]:

        st.warning(
            f"The result reached the maximum "
            f"limit of {MAX_RESULT_ROWS:,} rows. "
            "Additional records may exist."
        )

    if df.empty:

        st.info(
            "Query executed successfully, "
            "but no matching records were found."
        )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Results CSV",
        data=csv_data,
        file_name="query_results.csv",
        mime="text/csv",
        key="query_results_download"
    )

    st.caption(
        "Execution time excludes AI generation "
        "and SQL validation."
    )

    with st.expander("View Executed SQL"):

        st.code(
            result["executed_sql"],
            language="sql"
        )

    if df.empty:
        return

    # -------------------------------------
    # Automatic Visualizations
    # -------------------------------------

    st.divider()

    try:

        render_visualizations(df)

    except Exception as e:

        st.warning(
            f"Visualization unavailable: {e}"
        )

    # -------------------------------------
    # Verified Business Findings
    # -------------------------------------

    st.divider()

    st.subheader(
        "💡 Verified Business Findings"
    )

    findings = build_verified_findings(
        df,
        result["row_limit_reached"]
    )

    for finding in findings:

        st.write(f"• {finding}")

    st.caption(
        "Findings are calculated directly "
        "from the returned SQL results."
    )

    # -------------------------------------
    # AI-Assisted Business Insights
    # -------------------------------------

    st.subheader(
        "🧠 AI-Assisted Business Insights"
    )

    saved = st.session_state.sql_result or {}

    question = saved.get(
        "question",
        ""
    )

    # Identify the exact question, query
    # and result to avoid stale insights.

    fingerprint = hashlib.sha256(
        csv_data
        + question.encode("utf-8")
        + result["executed_sql"].encode("utf-8")
    ).hexdigest()

    previous = st.session_state.get(
        "business_insights"
    )

    if (
        previous
        and previous["fingerprint"] != fingerprint
    ):

        st.session_state.business_insights = None

    if st.button(
        "✨ Generate Business Insights",
        key="generate_business_insights"
    ):

        with st.spinner(
            "Analyzing verified findings..."
        ):

            insights = generate_business_insights(
                question,
                df,
                result["row_limit_reached"]
            )

            st.session_state.business_insights = {
                "fingerprint": fingerprint,
                "insights": insights
            }

    stored = st.session_state.get(
        "business_insights"
    )

    if (
        stored
        and stored["fingerprint"] == fingerprint
    ):

        insights = stored["insights"]

        if insights["source"] == (
            "Deterministic fallback"
        ):

            st.info(
                "AI unavailable or response invalid. "
                "Showing verified fallback suggestions."
            )

        else:

            st.success(
                "Business recommendations generated."
            )

        st.markdown(
            "**Recommended Next Steps**"
        )

        for recommendation in insights[
            "recommendations"
        ]:

            st.write(f"• {recommendation}")

        st.caption(
            f"Insight source: "
            f"{insights['source']}"
        )

        st.caption(
            "Recommendations are investigation "
            "suggestions, not proven causal conclusions."
        )

# -----------------------------------------
# Application Header
# -----------------------------------------

st.title("🤖 AI SQL Analytics Assistant")

st.write(
    "Explore your database using natural language, "
    "AI-generated SQL and secure query execution."
)


# -----------------------------------------
# Database Management
# -----------------------------------------

st.sidebar.header("📁 Database Management")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV Dataset",
    type=["csv"]
)

table_name = st.sidebar.text_input(
    "Enter Table Name",
    value="employees"
)

if uploaded_file is not None:

    if st.sidebar.button("Import Dataset"):

        try:

            rows, columns = import_csv_to_database(
                uploaded_file,
                table_name.strip()
            )

            clear_results()

            st.sidebar.success(
                "Dataset imported successfully!"
            )

            st.success(
                f"Imported {rows:,} rows "
                f"and {columns} columns."
            )

        except Exception as e:

            st.sidebar.error(
                f"Import failed: {e}"
            )


# -----------------------------------------
# AI Configuration
# -----------------------------------------

st.sidebar.divider()

st.sidebar.header("🧠 AI Configuration")

st.sidebar.write("Model: sql-assistant")
st.sidebar.write("Database: SQLite")
st.sidebar.write("Mode: Secure SQL Execution")


# -----------------------------------------
# Security Configuration
# -----------------------------------------

st.sidebar.divider()

st.sidebar.header("🛡️ Security Configuration")

st.sidebar.success("SQL Validator Enabled")

st.sidebar.write("Read-only execution: Enabled")
st.sidebar.write("Schema validation: Enabled")
st.sidebar.write("SQLite authorizer: Enabled")

st.sidebar.write(
    f"Maximum result rows: {MAX_RESULT_ROWS:,}"
)

st.sidebar.write(
    f"Query timeout: {QUERY_TIMEOUT} seconds"
)


# -----------------------------------------
# Database Explorer
# -----------------------------------------

st.header("🗄️ Database Explorer")

tables = get_tables()

if not tables:

    st.info(
        "No database tables available. "
        "Upload a CSV dataset to get started."
    )

    st.stop()


selected_table = st.selectbox(
    "Select a Table",
    tables
)

try:

    schema = get_table_schema(selected_table)

    preview = preview_table(selected_table)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Available Tables",
        len(tables)
    )

    col2.metric(
        "Total Records",
        f"{schema['row_count']:,}"
    )

    col3.metric(
        "Table Columns",
        len(schema["columns"])
    )

    tab1, tab2, tab3 = st.tabs([
        "Data Preview",
        "Table Schema",
        "AI Schema Context"
    ])

    with tab1:

        st.subheader("Table Preview")

        st.dataframe(
            preview,
            use_container_width=True
        )

    with tab2:

        st.subheader("Column Metadata")

        st.dataframe(
            pd.DataFrame(schema["columns"]),
            use_container_width=True,
            hide_index=True
        )

        st.subheader(
            "Foreign Key Relationships"
        )

        if schema["foreign_keys"]:

            st.dataframe(
                pd.DataFrame(
                    schema["foreign_keys"]
                ),
                use_container_width=True
            )

        else:

            st.info(
                "No foreign key relationships "
                "defined."
            )

    with tab3:

        st.subheader(
            "LLM-Ready Database Context"
        )

        if st.button(
            "Generate Schema Context"
        ):

            st.session_state.schema_context = (
                generate_schema_context()
            )

        if st.session_state.schema_context:

            st.json(
                json.loads(
                    st.session_state.schema_context
                )
            )

            st.download_button(
                "Download Schema JSON",
                data=st.session_state.schema_context,
                file_name="database_schema.json",
                mime="application/json"
            )

except Exception as e:

    st.error(f"Database error: {e}")


# -----------------------------------------
# Analytics Workspace
# -----------------------------------------

st.divider()

st.header("🤖 AI Analytics Workspace")

mode = st.radio(
    "Select Mode",
    [
        "Ask Your Database",
        "SQL Security Testing Lab"
    ],
    horizontal=True
)


# -----------------------------------------
# Mode 1: Natural Language Analytics
# -----------------------------------------

if mode == "Ask Your Database":

    st.subheader("💬 Ask Your Database")

    analysis_tables = st.multiselect(
        "Select tables for analysis",
        options=tables,
        default=[selected_table],
        key="analysis_tables",
        on_change=clear_results
    )

    question = st.text_area(
        "Enter your business question",
        placeholder=(
            "Which department has the "
            "highest attrition rate?"
        ),
        height=100,
        max_chars=2000
    )

    st.caption(
        f"AI uses metadata from {len(analysis_tables)} selected table(s). "
        "Select multiple tables for JOIN queries. This is not an access-control setting."
    )

    if st.button(
        "✨ Generate & Validate SQL",
        type="primary",
        disabled=not analysis_tables
    ):

        st.session_state.sql_result = None
        st.session_state.query_result = None
        st.session_state.business_insights = None

        if not question.strip():

            st.warning(
                "Please enter a business question."
            )

        else:

            try:

                with st.spinner(
                    "Generating and validating SQL..."
                ):

                    start_time = time.perf_counter()

                    result = generate_sql(question, selected_tables=analysis_tables)

                    validation = None

                    if result["status"] == "success":

                        validation = validate_sql(
                            result["sql"]
                        )

                    elapsed_time = (
                        time.perf_counter()
                        - start_time
                    )

                    st.session_state.sql_result = {
                        "question": question.strip(),
                        "selected_tables": sorted(analysis_tables),
                        "result": result,
                        "validation": validation,
                        "elapsed_time": elapsed_time
                    }

            except Exception as e:

                st.error(
                    f"SQL generation failed: {e}"
                )


    saved = st.session_state.sql_result

    if saved:

        if (saved["question"] != question.strip()
                or saved.get("selected_tables") != sorted(analysis_tables)):

            st.session_state.query_result = None

            st.info(
                "Question or table selection changed. Generate SQL again."
            )

        else:

            result = saved["result"]

            st.caption(
                f"Generation and validation time: "
                f"{saved['elapsed_time']:.2f} seconds"
            )

            if result["status"] == "success":

                st.subheader("Generated SQL")

                st.code(
                    result["sql"],
                    language="sql"
                )

                st.download_button(
                    "Download Generated SQL",
                    data=result["sql"],
                    file_name="generated_query.sql",
                    mime="text/plain"
                )

                st.subheader(
                    "AI Query Explanation"
                )

                st.write(result["explanation"])

                st.caption(
                    "AI explanation has not been "
                    "independently verified."
                )

                st.divider()

                st.subheader(
                    "🛡️ Security Validation"
                )

                validation = saved["validation"]

                if validation:

                    display_validation(
                        validation,
                        prefix="ai"
                    )

                    if validation["valid"]:

                        if st.button(
                            "▶ Execute SQL Query",
                            type="primary"
                        ):

                            st.session_state.query_result = None

                            with st.spinner(
                                "Executing validated SQL..."
                            ):

                                execution_result = (
                                    execute_query(
                                        result["sql"]
                                    )
                                )

                                st.session_state.query_result = {
                                    "question": question.strip(),
                                    "sql": result["sql"],
                                    "result": execution_result
                                }

                        execution = (
                            st.session_state.query_result
                        )

                        if execution:

                            if (
                                execution["question"]
                                == question.strip()
                                and execution["sql"]
                                == result["sql"]
                            ):

                                display_query_result(
                                    execution["result"]
                                )

                    else:

                        st.warning(
                            "Execution blocked because "
                            "SQL validation failed."
                        )

            elif result["status"] == "unsupported":

                st.warning(
                    "Question cannot be answered "
                    "using the available database."
                )

                st.write(result["explanation"])

            else:

                st.info(
                    "Additional clarification required."
                )

                st.write(result["explanation"])


# -----------------------------------------
# Mode 2: SQL Security Testing Lab
# -----------------------------------------

else:

    st.subheader("🧪 SQL Security Testing Lab")

    st.write(
        "Test the SQL validator independently "
        "without calling the AI model."
    )

    st.warning(
        "Queries in this testing lab are "
        "validated but not executed."
    )

    manual_sql = st.text_area(
        "Enter SQL Query",
        value="SELECT COUNT(*) FROM employees;",
        height=180,
        key="manual_sql_input"
    )

    if st.button(
        "🛡️ Validate SQL",
        type="primary"
    ):

        st.session_state.manual_validation = {
            "input": manual_sql.strip(),
            "result": validate_sql(manual_sql)
        }

    manual_saved = (
        st.session_state.manual_validation
    )

    if manual_saved:

        if (
            manual_saved["input"]
            == manual_sql.strip()
        ):

            display_validation(
                manual_saved["result"],
                prefix="manual"
            )

        else:

            st.info(
                "SQL changed. Validate the "
                "updated query."
            )