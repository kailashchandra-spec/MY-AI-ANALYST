import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# --------------------------------
# PAGE SETTINGS
# --------------------------------

st.set_page_config(
    page_title="MY AI ANALYST",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# PROFESSIONAL CSS
# --------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #080B12;
    color: white;
}

h1, h2, h3, h4, p, label, span {
    color: white;
}

.main-title {
    color: #00FFB3;
    font-size: 42px;
    font-weight: 900;
    text-align: center;
}

.subtitle {
    color: #00D9FF;
    text-align: center;
    font-size: 17px;
}

.kpi-card {
    background: #111827;
    border: 1px solid #00FFB3;
    border-radius: 14px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 0 12px #00FFB355;
}

.kpi-title {
    color: #00D9FF;
    font-size: 15px;
    font-weight: bold;
}

.kpi-value {
    color: #00FFB3;
    font-size: 30px;
    font-weight: 900;
}

section[data-testid="stSidebar"] {
    background: #111827;
}

.stButton > button {
    background: #00FFB3;
    color: #080B12;
    border: none;
    border-radius: 8px;
    font-weight: bold;
}

.stButton > button:hover {
    background: #00D9FF;
    color: #080B12;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #00FFB3;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# HEADER
# --------------------------------

st.markdown(
    '<div class="main-title">⚡ MY AI ANALYST</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your Intelligent Data Analysis Dashboard</div>',
    unsafe_allow_html=True
)

st.write("")


# --------------------------------
# SESSION STATE
# --------------------------------

if "data" not in st.session_state:
    st.session_state.data = None

if "uploaded_name" not in st.session_state:
    st.session_state.uploaded_name = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("⚡ CONTROL PANEL")

uploaded_file = st.sidebar.file_uploader(
    "Upload Your Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    try:
        if uploaded_file.name.lower().endswith(".csv"):
            new_df = pd.read_csv(uploaded_file)
        else:
            new_df = pd.read_excel(uploaded_file)

        if st.session_state.uploaded_name != uploaded_file.name:
            st.session_state.data = new_df.copy()
            st.session_state.uploaded_name = uploaded_file.name
            st.session_state.chat_history = []

        st.sidebar.success("Dataset Uploaded Successfully!")

    except Exception as e:
        st.sidebar.error(f"File Error: {e}")


# --------------------------------
# CHECK DATA
# --------------------------------

if st.session_state.data is None:

    st.info("Upload a CSV or Excel file from the sidebar to begin.")

    st.markdown("""
    ### Dashboard Features

    - Automatic Data Analysis
    - Smart Insights
    - Interactive Visualization
    - Top 10 Analysis
    - Correlation Heatmap
    - Data Cleaning
    - AI Data Chatbot
    """)

    st.stop()


df = st.session_state.data.copy()

if df.empty:
    st.warning("Your dataset is empty.")
    st.stop()


# --------------------------------
# KPI CARDS
# --------------------------------

st.markdown("## 📊 Dashboard Overview")

total_rows = len(df)
total_columns = len(df.columns)
missing_values = int(df.isnull().sum().sum())
duplicate_rows = int(df.duplicated().sum())

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">TOTAL ROWS</div><div class="kpi-value">{total_rows:,}</div></div>',
        unsafe_allow_html=True
    )

with k2:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">TOTAL COLUMNS</div><div class="kpi-value">{total_columns:,}</div></div>',
        unsafe_allow_html=True
    )

with k3:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">MISSING VALUES</div><div class="kpi-value">{missing_values:,}</div></div>',
        unsafe_allow_html=True
    )

with k4:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">DUPLICATES</div><div class="kpi-value">{duplicate_rows:,}</div></div>',
        unsafe_allow_html=True
    )


# --------------------------------
# TABS
# --------------------------------

tab_overview, tab_insights, tab_visualize, tab_top10, tab_clean, tab_chat, tab_about = st.tabs([
    "📋 Data Overview",
    "🧠 Smart Insights",
    "📈 Visualization",
    "🏆 Top 10 Analysis",
    "🧹 Data Cleaning",
    "🤖 Data Chatbot",
    "ℹ️ About & Ownership"
])


# --------------------------------
# DATA OVERVIEW
# --------------------------------

with tab_overview:

    st.subheader("Dataset Preview")

    st.dataframe(
        df.head(100),
        use_container_width=True
    )

    st.subheader("Column Information")

    info_df = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(info_df, use_container_width=True)

    st.subheader("Statistical Summary")

    st.dataframe(
        df.describe(include="all").transpose(),
        use_container_width=True
    )


# --------------------------------
# SMART INSIGHTS
# --------------------------------

with tab_insights:

    st.subheader("🧠 Automatic Smart Insights")

    st.success(
        f"Dataset contains {total_rows:,} rows and {total_columns:,} columns."
    )

    if missing_values > 0:
        st.warning(f"{missing_values:,} missing values found.")
    else:
        st.success("No missing values found.")

    if duplicate_rows > 0:
        st.warning(f"{duplicate_rows:,} duplicate records found.")
    else:
        st.success("No duplicate records found.")

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    if numeric_cols:

        st.markdown("### Numeric Column Analysis")

        for col in numeric_cols:

            mean_value = df[col].mean()
            max_value = df[col].max()
            min_value = df[col].min()

            st.write(
                f"**{col}** | Average: {mean_value:,.2f} | "
                f"Maximum: {max_value:,.2f} | Minimum: {min_value:,.2f}"
            )

        st.markdown("### Correlation Heatmap")

        if len(numeric_cols) >= 2:

            corr = df[numeric_cols].corr()

            fig = px.imshow(
                corr,
                text_auto=True,
                color_continuous_scale=[
                    "#080B12",
                    "#FF00E6",
                    "#00D9FF",
                    "#00FFB3"
                ],
                title="Feature Correlation Heatmap"
            )

            fig.update_layout(
                paper_bgcolor="#080B12",
                plot_bgcolor="#111827",
                font_color="#FFFFFF",
                title_font_color="#00FFB3"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("At least two numeric columns are needed for correlation.")

    else:
        st.info("No numeric columns found.")


# --------------------------------
# VISUALIZATION
# --------------------------------

with tab_visualize:

    st.subheader("⚡ Interactive Visualization")

    all_columns = df.columns.tolist()
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    chart_type = st.selectbox(
        "Select Chart Type",
        [
            "Bar Chart",
            "Line Chart",
            "Pie Chart",
            "Scatter Plot",
            "Histogram",
            "Box Plot"
        ]
    )

    fig = None

    if chart_type == "Bar Chart":

        if numeric_cols:

            x_col = st.selectbox(
                "Select Category Column",
                all_columns,
                key="bar_x"
            )

            available_y = [
                col for col in numeric_cols if col != x_col
            ]

            if available_y:

                y_col = st.selectbox(
                    "Select Value Column",
                    available_y,
                    key="bar_y"
                )

                chart_data = df.groupby(
                    x_col,
                    dropna=False,
                    as_index=False
                )[y_col].sum()

                fig = px.bar(
                    chart_data,
                    x=x_col,
                    y=y_col,
                    color_discrete_sequence=["#00FF00"],
                    title=f"{y_col} by {x_col}"
                )

            else:
                st.warning("X-axis aur Y-axis ke liye alag columns select karo.")

        else:
            st.warning("Bar Chart needs a numeric column.")

    elif chart_type == "Line Chart":

        if numeric_cols:

            x_col = st.selectbox(
                "Select X Axis",
                all_columns,
                key="line_x"
            )

            available_y = [
                col for col in numeric_cols if col != x_col
            ]

            if available_y:

                y_col = st.selectbox(
                    "Select Y Axis",
                    available_y,
                    key="line_y"
                )

                fig = px.line(
                    df,
                    x=x_col,
                    y=y_col,
                    markers=True,
                    color_discrete_sequence=["#00FFFF"],
                    title=f"{y_col} Trend"
                )

            else:
                st.warning("Select a different numeric Y-axis column.")

        else:
            st.warning("Line Chart needs numeric columns.")

    elif chart_type == "Pie Chart":

        category_col = st.selectbox(
            "Select Category",
            all_columns,
            key="pie_category"
        )

        pie_data = (
            df[category_col]
            .value_counts()
            .head(10)
            .reset_index()
        )

        pie_data.columns = [category_col, "Count"]

        fig = px.pie(
            pie_data,
            names=category_col,
            values="Count",
            color_discrete_sequence=[
                "#FF00E6",
                "#A855F7",
                "#00FF00",
                "#00D9FF",
                "#FFFF00",
                "#FF6600"
            ],
            title=f"Distribution of {category_col}"
        )

    elif chart_type == "Scatter Plot":

        if len(numeric_cols) >= 2:

            x_col = st.selectbox(
                "Select X Axis",
                numeric_cols,
                key="scatter_x"
            )

            available_y = [
                col for col in numeric_cols if col != x_col
            ]

            y_col = st.selectbox(
                "Select Y Axis",
                available_y,
                key="scatter_y"
            )

            fig = px.scatter(
                df,
                x=x_col,
                y=y_col,
                color_discrete_sequence=["#FF00FF"],
                title=f"{x_col} vs {y_col}"
            )

        else:
            st.warning("Scatter Plot needs at least two numeric columns.")

    elif chart_type == "Histogram":

        if numeric_cols:

            x_col = st.selectbox(
                "Select Numeric Column",
                numeric_cols,
                key="hist_x"
            )

            fig = px.histogram(
                df,
                x=x_col,
                color_discrete_sequence=["#FFFF00"],
                title=f"Distribution of {x_col}"
            )

        else:
            st.warning("Histogram needs a numeric column.")

    elif chart_type == "Box Plot":

        if numeric_cols:

            x_col = st.selectbox(
                "Select Numeric Column",
                numeric_cols,
                key="box_x"
            )

            fig = px.box(
                df,
                y=x_col,
                color_discrete_sequence=["#00D9FF"],
                title=f"Box Plot of {x_col}"
            )

        else:
            st.warning("Box Plot needs a numeric column.")

    if fig is not None:

        fig.update_layout(
            paper_bgcolor="#080B12",
            plot_bgcolor="#111827",
            font_color="#FFFFFF",
            title_font_color="#00FFB3",
            title_font_size=22,
            xaxis=dict(gridcolor="#253044"),
            yaxis=dict(gridcolor="#253044"),
            margin=dict(l=30, r=30, t=70, b=30)
        )

        st.plotly_chart(fig, use_container_width=True)


# --------------------------------
# TOP 10 ANALYSIS
# --------------------------------

with tab_top10:

    st.subheader("🏆 Top 10 Records Analysis")

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    if numeric_cols:

        selected_col = st.selectbox(
            "Choose Numeric Column",
            numeric_cols,
            key="top10_col"
        )

        sort_order = st.radio(
            "Choose Ranking",
            ["Highest 10", "Lowest 10"],
            horizontal=True
        )

        if sort_order == "Highest 10":
            top_data = df.nlargest(10, selected_col)
        else:
            top_data = df.nsmallest(10, selected_col)

        st.dataframe(top_data, use_container_width=True)

        fig = px.bar(
            top_data,
            x=top_data.index.astype(str),
            y=selected_col,
            color_discrete_sequence=["#00FFB3"],
            title=f"{sort_order} - {selected_col}"
        )

        fig.update_layout(
            paper_bgcolor="#080B12",
            plot_bgcolor="#111827",
            font_color="#FFFFFF",
            title_font_color="#00D9FF"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("No numeric columns available.")


# --------------------------------
# DATA CLEANING
# --------------------------------

with tab_clean:

    st.subheader("🧹 Data Cleaning Center")

    st.write("Current Dataset:", df.shape)

    st.markdown("### Missing Values")

    missing_df = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Missing Values": df.isnull().sum().values
    })

    st.dataframe(missing_df, use_container_width=True)

    if st.button("Remove Duplicate Rows"):

        cleaned_df = df.drop_duplicates()

        removed = len(df) - len(cleaned_df)

        st.session_state.data = cleaned_df.copy()

        st.success(f"{removed} duplicate rows removed.")

        st.rerun()

    st.markdown("### Fill Missing Values")

    missing_col = st.selectbox(
        "Select Column",
        df.columns.tolist(),
        key="clean_column"
    )

    fill_method = st.selectbox(
        "Choose Method",
        ["Mean", "Median", "Mode", "Zero"],
        key="fill_method"
    )

    if st.button("Apply Missing Value Cleaning"):

        cleaned_df = df.copy()

        if cleaned_df[missing_col].isnull().sum() == 0:

            st.info("No missing values in this column.")

        elif fill_method in ["Mean", "Median"]:

            if not pd.api.types.is_numeric_dtype(cleaned_df[missing_col]):
                st.error("Mean and Median work only with numeric columns.")

            else:

                if fill_method == "Mean":
                    fill_value = cleaned_df[missing_col].mean()
                else:
                    fill_value = cleaned_df[missing_col].median()

                cleaned_df[missing_col] = cleaned_df[missing_col].fillna(
                    fill_value
                )

                st.session_state.data = cleaned_df.copy()

                st.success("Missing values cleaned successfully.")

                st.rerun()

        elif fill_method == "Mode":

            modes = cleaned_df[missing_col].mode()

            if not modes.empty:

                cleaned_df[missing_col] = cleaned_df[missing_col].fillna(
                    modes.iloc[0]
                )

                st.session_state.data = cleaned_df.copy()

                st.success("Missing values cleaned successfully.")

                st.rerun()

        else:

            cleaned_df[missing_col] = cleaned_df[missing_col].fillna(0)

            st.session_state.data = cleaned_df.copy()

            st.success("Missing values cleaned successfully.")

            st.rerun()

    st.markdown("### Download Cleaned Dataset")

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Cleaned CSV",
        data=csv_data,
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )


# --------------------------------
# DATA CHATBOT FUNCTION
# --------------------------------

def answer_data_question(question, data):

    q = question.strip().lower()

    if not q:
        return "Please type a question about your dataset."

    numeric = data.select_dtypes(include=np.number).columns.tolist()
    columns = [str(c) for c in data.columns]

    matched = next(
        (c for c in columns if c.lower() in q),
        None
    )

    if any(k in q for k in ["row", "rows", "record", "records", "पंक्तियां"]):
        return f"Your dataset has **{len(data):,} rows**."

    if any(k in q for k in ["column", "columns", "कॉलम"]):
        return f"Your dataset has **{len(columns)} columns**: {', '.join(columns)}."

    if any(k in q for k in ["missing", "null", "blank", "खाली"]):

        total = int(data.isna().sum().sum())
        details = data.isna().sum()

        result = "\n".join([
            f"- {c}: {int(v)}"
            for c, v in details.items()
        ])

        return f"Total missing values: **{total:,}**\n\n{result}"

    if any(k in q for k in ["duplicate", "duplicates", "दोहराव"]):
        return f"Your dataset contains **{int(data.duplicated().sum()):,} duplicate rows**."

    if any(k in q for k in ["describe", "summary", "overview", "सारांश"]):

        summary = data.describe(
            include="all"
        ).transpose().fillna("-")

        return "**Dataset Summary**\n\n" + summary.to_string()

    if matched is None and numeric:

        matched = next(
            (c for c in numeric if c.lower() in q),
            None
        )

    if matched is not None:

        series = data[matched]

        if pd.api.types.is_numeric_dtype(series):

            if any(k in q for k in ["average", "mean", "औसत"]):
                return f"Average of **{matched}** is **{series.mean():,.2f}**."

            if "median" in q:
                return f"Median of **{matched}** is **{series.median():,.2f}**."

            if any(k in q for k in ["maximum", "highest", "max", "अधिकतम"]):

                if series.dropna().empty:
                    return "This column has no numeric values."

                idx = series.idxmax()

                return (
                    f"Highest **{matched}** is **{series.loc[idx]:,.2f}**."
                    f"\n\nRecord:\n\n{data.loc[[idx]].to_string(index=False)}"
                )

            if any(k in q for k in ["minimum", "lowest", "min", "न्यूनतम"]):

                if series.dropna().empty:
                    return "This column has no numeric values."

                idx = series.idxmin()

                return (
                    f"Lowest **{matched}** is **{series.loc[idx]:,.2f}**."
                    f"\n\nRecord:\n\n{data.loc[[idx]].to_string(index=False)}"
                )

            if any(k in q for k in ["sum", "total", "कुल"]):
                return f"Total of **{matched}** is **{series.sum():,.2f}**."

            if "count" in q or "कितने" in q:
                return f"Non-empty values in **{matched}**: **{int(series.count()):,}**."

            return (
                f"**{matched} Statistics**\n\n"
                f"- Sum: {series.sum():,.2f}\n"
                f"- Average: {series.mean():,.2f}\n"
                f"- Median: {series.median():,.2f}\n"
                f"- Maximum: {series.max():,.2f}\n"
                f"- Minimum: {series.min():,.2f}"
            )

        else:

            counts = series.value_counts(dropna=False).head(10)

            return f"Top values in **{matched}**:\n\n{counts.to_string()}"

    if any(k in q for k in ["help", "what can", "kya puch", "मदद"]):

        return (
            "You can ask:\n\n"
            "- Total Sales\n"
            "- Average Profit\n"
            "- Highest Sales\n"
            "- Lowest Quantity\n"
            "- Missing Values\n"
            "- Duplicate Rows\n"
            "- Number of Rows\n"
            "- Dataset Summary\n\n"
            "Use the actual column names from your dataset."
        )

    return (
        "I couldn't match that question. Try asking about "
        "total, average, maximum, minimum, missing values, "
        "duplicates, rows, columns or summary."
    )


# --------------------------------
# DATA CHATBOT
# --------------------------------

with tab_chat:

    st.subheader("🤖 Ask Your Dataset")

    st.caption("Local Data Assistant | No API Key | No Extra Cost")

    st.info(
        "Ask questions in English or Hinglish. "
        "Example: What is the average Sales? / Total profit kitna hai?"
    )

    for item in st.session_state.chat_history:

        with st.chat_message(item["role"]):
            st.markdown(item["content"])

    prompt = st.chat_input(
        "Ask a question about your uploaded data..."
    )

    if prompt:

        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })

        response = answer_data_question(prompt, df)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    if st.button("Clear Chat History"):

        st.session_state.chat_history = []

        st.rerun()


# --------------------------------
# ABOUT & OWNERSHIP
# --------------------------------

with tab_about:

    st.subheader("⚡ MY AI ANALYST")

    st.markdown("""
    **Your Intelligent Data Analysis Dashboard**

    Upload a CSV or Excel dataset to explore data, generate
    automatic insights, create interactive charts, clean records,
    and ask questions through the built-in data assistant.
    """)

    st.markdown("### Ownership & Credits")

    st.success("Created by Kailash Chandra")

    st.write("**Technology:** Python • Streamlit • Pandas • NumPy • Plotly")

    st.write("**Version:** 1.1")

    st.caption(
        "Creator credit displayed for project identification."
    )


# --------------------------------
# FOOTER
# --------------------------------

st.markdown("---")

st.markdown(
    """
    <center style='color:#00FFB3;'>
    ⚡ MY AI ANALYST | Created by Kailash Chandra |
    Built with Python & Streamlit
    </center>
    """,
    unsafe_allow_html=True
)