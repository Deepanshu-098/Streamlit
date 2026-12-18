import streamlit as st
import pandas as pd

# Page Configuration
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# Dashboard Title
st.title("📊 Sales Analytics Dashboard")
st.write("Analyse and visualize your sales dataset")
st.divider()

# Upload Dataset
uploaded_file = st.sidebar.file_uploader(
    "Upload Sales Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    # Read Dataset
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f"Unable to read dataset: {e}")
        st.stop()

    df.columns = df.columns.str.strip()

    st.sidebar.success("Dataset uploaded successfully!")

    # Dataset Overview
    st.subheader("📋 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", len(df))
    col2.metric("Total Columns", len(df.columns))
    col3.metric("Missing Values", int(df.isnull().sum().sum()))

    # Dataset Preview
    with st.expander("View Original Dataset"):
        st.dataframe(df)

    # Identify Columns
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        exclude="number"
    ).columns.tolist()

    if not numeric_columns:
        st.error("No numerical columns found.")
        st.stop()

    # Sidebar Settings
    st.sidebar.header("Dashboard Settings")

    sales_column = st.sidebar.selectbox(
        "Select Sales Column",
        numeric_columns
    )

    category_options = [
        col for col in df.columns
        if col != sales_column
    ]

    if not category_options:
        st.warning("Dataset needs another column for grouping.")
        st.stop()

    category_column = st.sidebar.selectbox(
        "Select Category Column",
        category_options
    )

    # Filter Dataset
    filtered_df = df.copy()

    if categorical_columns:

        filter_column = st.sidebar.selectbox(
            "Filter By",
            categorical_columns
        )

        options = df[filter_column].dropna().unique().tolist()

        selected_values = st.sidebar.multiselect(
            "Select Values",
            options,
            default=options
        )

        filtered_df = df[
            df[filter_column].isin(selected_values)
        ]

    if filtered_df.empty:
        st.warning("No data available for selected filters.")
        st.stop()

    # Key Performance Indicators
    st.divider()
    st.subheader("📈 Key Performance Indicators")

    total_sales = filtered_df[sales_column].sum()
    average_sales = filtered_df[sales_column].mean()
    maximum_sales = filtered_df[sales_column].max()
    minimum_sales = filtered_df[sales_column].min()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Sales", f"{total_sales:,.2f}")
    c2.metric("Average Sales", f"{average_sales:,.2f}")
    c3.metric("Maximum Sales", f"{maximum_sales:,.2f}")
    c4.metric("Minimum Sales", f"{minimum_sales:,.2f}")

    # Grouped Sales Data
    grouped_data = filtered_df.groupby(
        category_column
    )[sales_column].sum().sort_values(ascending=False)

    # Sales Visualizations
    st.divider()
    st.subheader("📊 Sales Visualizations")

    chart1, chart2 = st.columns(2)

    with chart1:

        st.markdown("### Category-wise Sales")
        st.bar_chart(grouped_data.head(15))

    with chart2:

        st.markdown("### Top 10 Sales Categories")
        st.bar_chart(grouped_data.head(10))

    # Sales Trend Analysis
    st.divider()
    st.subheader("📅 Sales Trend Analysis")

    date_column = st.selectbox(
        "Select Date Column",
        [None] + category_options,
        format_func=lambda x: "Select a date column" if x is None else x
    )

    if date_column is not None:

        trend_df = filtered_df.copy()

        trend_df[date_column] = pd.to_datetime(
            trend_df[date_column],
            errors="coerce"
        )

        trend_df = trend_df.dropna(
            subset=[date_column]
        )

        if not trend_df.empty:

            trend_data = trend_df.groupby(
                date_column
            )[sales_column].sum().sort_index()

            st.markdown("### Sales Line Chart")
            st.line_chart(trend_data)

            st.markdown("### Sales Area Chart")
            st.area_chart(trend_data)

        else:
            st.warning("No valid dates found.")

    # Category-wise Sales Summary
    st.divider()
    st.subheader("📦 Category-wise Sales Summary")

    st.dataframe(grouped_data.reset_index())

    # Statistical Summary
    st.divider()
    st.subheader("📑 Statistical Summary")

    st.dataframe(
        filtered_df[numeric_columns].describe()
    )

    # Filtered Dataset
    st.divider()
    st.subheader("🔍 Filtered Sales Dataset")

    st.dataframe(filtered_df)

    # Download Filtered Dataset
    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Dataset",
        data=csv,
        file_name="filtered_sales.csv",
        mime="text/csv"
    )

else:

    st.info("👈 Please upload a CSV or Excel dataset from the sidebar.")

# Footer
st.divider()
st.caption("Sales Analytics Dashboard | Developed using Python and Streamlit")