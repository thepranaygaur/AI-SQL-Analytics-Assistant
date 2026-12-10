
import pandas as pd
import plotly.express as px
import streamlit as st


MAX_CHART_CATEGORIES = 30
MAX_SCATTER_POINTS = 1000


def get_numeric_columns(df):

    columns = []

    for column in df.select_dtypes(
        include="number"
    ).columns:

        name = str(column).lower()

        # Avoid obvious identifiers.

        if (
            name == "id"
            or name.endswith("_id")
            or name.endswith("id")
            or name in {
                "employeenumber",
                "employee_number",
                "row_number"
            }
        ):
            continue

        if df[column].notna().any():
            columns.append(column)

    return columns


def get_category_columns(df):

    return [
        column
        for column in df.select_dtypes(
            include=["object", "string", "category"]
        ).columns
        if 2 <= df[column].nunique()
        <= MAX_CHART_CATEGORIES
        and df[column].is_unique
        and df[column].notna().all()
    ]


def get_date_columns(df):

    date_columns = []

    for column in df.columns:

        series = df[column]

        if pd.api.types.is_datetime64_any_dtype(
            series
        ):

            date_columns.append(column)

        elif pd.api.types.is_string_dtype(series):

            values = series.dropna().astype(str)

            if values.empty:
                continue

            # Conservative ISO date detection.

            if values.str.fullmatch(
                r"\d{4}-\d{2}-\d{2}"
            ).all():

                parsed = pd.to_datetime(
                    values,
                    errors="coerce"
                )

                if parsed.notna().all():
                    date_columns.append(column)

    return date_columns


def format_metric(value):

    if pd.isna(value):
        return "NULL"

    if pd.api.types.is_integer(value):
        return f"{value:,}"

    if isinstance(value, float):
        return f"{value:,.2f}"

    return str(value)


def render_visualizations(df):

    st.subheader("📈 Automatic Visualizations")

    if df.empty:

        st.info(
            "No matching records to visualize."
        )

        return

    numeric = get_numeric_columns(df)

    categories = get_category_columns(df)

    dates = get_date_columns(df)

    categories = [
        column
        for column in categories
        if column not in dates
    ]

    # Single-row aggregate results.

    if len(df) == 1:

        if not numeric:

            st.info(
                "No numerical metrics available."
            )

            return

        metrics = numeric[:12]

        for start in range(0, len(metrics), 4):

            group = metrics[start:start + 4]

            containers = st.columns(len(group))

            for container, column in zip(
                containers, group
            ):

                container.metric(
                    str(column)
                    .replace("_", " ")
                    .title(),
                    format_metric(
                        df[column].iloc[0]
                    )
                )

        if len(numeric) > 12:

            st.caption(
                "Showing the first 12 metrics. "
                "All values remain in the result table."
            )

        return

    if not numeric:

        st.info(
            "No suitable numerical columns "
            "available for visualization."
        )

        return

    chart_options = []

    if dates:
        chart_options.append("Line Chart")

    if categories:
        chart_options.append("Bar Chart")

    if len(numeric) >= 2:
        chart_options.append("Scatter Plot")

    chart_options.append("Histogram")

    chart_type = st.selectbox(
        "Chart Type",
        chart_options,
        key="auto_chart_type"
    )

    chart_df = df.copy()

    if chart_type == "Bar Chart":

        x = st.selectbox(
            "Category",
            categories,
            key="bar_x"
        )

        y = st.selectbox(
            "Metric",
            numeric,
            key="bar_y"
        )

        fig = px.bar(
            chart_df,
            x=x,
            y=y,
            color=x,
            title=f"{y} by {x}"
        )

        fig.update_layout(
            showlegend=False
        )

    elif chart_type == "Line Chart":

        x = st.selectbox(
            "Date Column",
            dates,
            key="line_x"
        )

        y = st.selectbox(
            "Metric",
            numeric,
            key="line_y"
        )

        chart_df[x] = pd.to_datetime(
            chart_df[x],
            errors="coerce"
        )

        chart_df = chart_df.dropna(
            subset=[x, y]
        ).sort_values(x)

        if chart_df[x].duplicated().any():

            st.warning(
                "Multiple values exist for the "
                "same date. Aggregate by date "
                "in SQL before plotting a trend."
            )

            return

        fig = px.line(
            chart_df,
            x=x,
            y=y,
            markers=True,
            title=f"{y} over time"
        )

    elif chart_type == "Scatter Plot":

        x = st.selectbox(
            "X-axis",
            numeric,
            key="scatter_x"
        )

        y_options = [
            column
            for column in numeric
            if column != x
        ]

        y = st.selectbox(
            "Y-axis",
            y_options,
            key="scatter_y"
        )

        chart_df = chart_df.dropna(
            subset=[x, y]
        )

        if len(chart_df) > MAX_SCATTER_POINTS:

            chart_df = chart_df.sample(
                MAX_SCATTER_POINTS,
                random_state=42
            )

            st.caption(
                "Scatter plot uses a sample "
                "of 1,000 result rows."
            )

        fig = px.scatter(
            chart_df,
            x=x,
            y=y,
            opacity=0.7,
            title=f"{y} vs {x}"
        )

    else:

        column = st.selectbox(
            "Numerical Column",
            numeric,
            key="histogram_column"
        )

        fig = px.histogram(
            chart_df,
            x=column,
            nbins=20,
            title=f"Distribution of {column}"
        )

    fig.update_layout(
        height=420,
        margin=dict(
            l=20,
            r=20,
            t=60,
            b=20
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Visualization represents returned SQL "
        "results, not necessarily the full database."
    )