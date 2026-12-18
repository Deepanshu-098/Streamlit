import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# Dashboard title
st.title("📊 Sales Analytics Dashboard")
st.markdown("Analyse and visualize your sales data")
st.divider()

# Upload dataset
uploaded_file = st.sidebar.file_uploader(
    "Upload Sales Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    # Read dataset
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    df.columns = df.columns.str.strip()

    st.sidebar.success("Dataset uploaded successfully!")

    # Dataset information
    st.subheader("📋 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", len(df))
    col2.metric("Total Columns", len(df.columns))
    col3.metric("Missing Values", int(df.isnull().sum().sum()))

    # Dataset preview
    with st.expander("View Uploaded Dataset"):
        st.dataframe(df, use_container_width=True)

    # Identify numerical and categorical columns
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        exclude="number"
    ).columns.tolist()

    if not numeric_columns:
        st.warning("No numerical columns found.")
        st.stop()

    # Sidebar controls
    st.sidebar.header("Dashboard Settings")

    sales_column = st.sidebar.selectbox(
        "Select Sales Column",
        numeric_columns
    )

    category_column = st.sidebar.selectbox(
        "Select Category Column",
        df.columns.tolist()
    )

    # Data filtering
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
        st.warning("No records match the selected filters.")
        st.stop()

    # Key performance indicators
    st.divider()
    st.subheader("📈 Key Performance Indicators")

    total_sales = filtered_df[sales_column].sum()
    average_sales = filtered_df[sales_column].mean()
    maximum_sales = filtered_df[sales_column].max()

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Sales", f"{total_sales:,.2f}")
    k2.metric("Average Sales", f"{average_sales:,.2f}")
    k3.metric("Maximum Sale", f"{maximum_sales:,.2f}")
    k4.metric("Transactions", len(filtered_df))

    # Grouped sales data
    grouped_data = filtered_df.groupby(
        category_column, as_index=False
    )[sales_column].sum()

    grouped_data = grouped_data.sort_values(
        sales_column, ascending=False
    )

    # Interactive charts
    st.divider()
    st.subheader("📊 Sales Visualizations")

    chart1, chart2 = st.columns(2)

    with chart1:

        fig_bar = px.bar(
            grouped_data.head(15),
            x=category_column,
            y=sales_column,
            color=category_column,
            title="Category-wise Sales"
        )

        st.plotly_chart(
            fig_bar,
            use_container_width=True
        )

    with chart2:

        pie_data = grouped_data[
            grouped_data[sales_column] > 0
        ].head(15)

        if not pie_data.empty:

            fig_pie = px.pie(
                pie_data,
                names=category_column,
                values=sales_column,
                hole=0.4,
                title="Sales Distribution"
            )

            st.plotly_chart(
                fig_pie,
                use_container_width=True
            )

    chart3, chart4 = st.columns(2)

    with chart3:

        fig_hist = px.histogram(
            filtered_df,
            x=sales_column,
            nbins=30,
            title="Sales Frequency Distribution"
        )

        st.plotly_chart(
            fig_hist,
            use_container_width=True
        )

    with chart4:

        fig_box = px.box(
            filtered_df,
            y=sales_column,
            title="Sales Statistical Analysis"
        )

        st.plotly_chart(
            fig_box,
            use_container_width=True
        )

    # Sales trend
    st.subheader("📅 Sales Trend Analysis")

    date_column = st.selectbox(
        "Select Date Column",
        ["None"] + df.columns.tolist()
    )

    if date_column != "None":

        trend_df = filtered_df.copy()

        trend_df[date_column] = pd.to_datetime(
            trend_df[date_column],
            errors="coerce"
        )

        trend_df = trend_df.dropna(
            subset=[date_column]
        )

        if not trend_df.empty:

            trend_df = trend_df.groupby(
                date_column, as_index=False
            )[sales_column].sum()

            fig_line = px.line(
                trend_df,
                x=date_column,
                y=sales_column,
                markers=True,
                title="Sales Over Time"
            )

            st.plotly_chart(
                fig_line,
                use_container_width=True
            )

        else:
            st.warning("No valid dates found.")

    # Statistical summary
    st.divider()
    st.subheader("📑 Statistical Summary")

    st.dataframe(
        filtered_df[numeric_columns].describe(),
        use_container_width=True
    )

    # Filtered dataset
    st.subheader("🔍 Filtered Sales Data")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    # Download dataset
    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Dataset",
        data=csv,
        file_name="filtered_sales.csv",
        mime="text/csv"
    )

else:

    st.info("👈 Upload a CSV or Excel dataset from the sidebar to get started.")

# Footer
st.divider()
st.markdown(
    "<center>Sales Analytics Dashboard | "
    "Developed using Python and Streamlit</center>",
    unsafe_allow_html=True
)