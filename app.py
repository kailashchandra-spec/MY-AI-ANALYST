import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os
from google import genai

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="MY AI ANALYST",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# GEMINI AI CONNECTION
# ==========================================

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_CONNECTED = False
client = None

try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")

    if api_key:
        client = genai.Client(api_key=api_key)
        GEMINI_CONNECTED = True

except Exception:
    GEMINI_CONNECTED = False
    client = None

# ==========================================
# NEON CSS
# ==========================================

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

</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">⚡ MY AI ANALYST</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your Intelligent Data Analysis Dashboard</div>',
    unsafe_allow_html=True
)

# ==========================================
# SESSION STATE
# ==========================================

if "data" not in st.session_state:
    st.session_state.data = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚡ CONTROL PANEL")

if GEMINI_CONNECTED:
    st.sidebar.success("🟢 Gemini API key loaded")
else:
    st.sidebar.warning("🟠 Gemini API key not configured")

# ==========================================
# GEMINI API TEST
# ==========================================

if st.sidebar.button("🔌 Test Gemini API"):

    if not GEMINI_CONNECTED or client is None:

        st.sidebar.error(
            "API key not found. Check Streamlit Secrets."
        )

    else:

        try:

            test_response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents="Reply with exactly: Gemini API connected successfully."
            )

            if test_response.text:

                st.sidebar.success(
                    "✅ Gemini API Connected!"
                )

                st.sidebar.caption(test_response.text)

            else:

                st.sidebar.warning(
                    "API responded, but returned no text."
                )

        except Exception as e:

            st.sidebar.error(
                "❌ Gemini API test failed"
            )

            st.sidebar.caption(str(e))

# ==========================================
# FILE UPLOADER
# ==========================================

uploaded_file = st.sidebar.file_uploader(
    "Upload Your Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    try:

        upload_key = f"{uploaded_file.name}_{uploaded_file.size}"

        if st.session_state.get("uploaded_key") != upload_key:

            if uploaded_file.name.lower().endswith(".csv"):

                try:

                    new_df = pd.read_csv(uploaded_file)

                except UnicodeDecodeError:

                    uploaded_file.seek(0)

                    new_df = pd.read_csv(
                        uploaded_file,
                        encoding="latin-1"
                    )

            else:

                new_df = pd.read_excel(uploaded_file)

            st.session_state.data = new_df.copy()

            st.session_state.uploaded_key = upload_key

            st.session_state.chat_history = []

        st.sidebar.success(
            "Dataset Uploaded Successfully!"
        )

    except Exception as e:

        st.sidebar.error(f"File Error: {e}")

# ==========================================
# CHECK DATA
# ==========================================

if st.session_state.data is None:

    st.info(
        "Upload a CSV or Excel file from the sidebar to begin."
    )

    st.markdown("""
    ### Dashboard Features

    - Automatic Data Analysis
    - Smart Insights
    - Interactive Visualization
    - Top 10 Analysis
    - Correlation Heatmap
    - Data Cleaning
    - AI Data Chatbot
    - Excel and CSV Analysis
    """)

    st.stop()

df = st.session_state.data.copy()

if df.empty:

    st.warning("Your dataset is empty.")

    st.stop()

# ==========================================
# KPI CARDS
# ==========================================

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

# ==========================================
# TABS
# ==========================================

tab_overview, tab_insights, tab_visualize, tab_top10, tab_clean, tab_chat, tab_about = st.tabs([
    "📋 Data Overview",
    "🧠 Smart Insights",
    "📈 Visualization",
    "🏆 Top 10 Analysis",
    "🧹 Data Cleaning",
    "🤖 AI Data Chatbot",
    "ℹ️ About"
])

# ==========================================
# DATA OVERVIEW
# ==========================================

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

    st.dataframe(
        info_df,
        use_container_width=True
    )

    st.subheader("Statistical Summary")

    st.dataframe(
        df.describe(include="all").transpose(),
        use_container_width=True
    )

# ==========================================
# SMART INSIGHTS
# ==========================================

with tab_insights:

    st.subheader("🧠 Automatic Smart Insights")

    st.success(
        f"Dataset contains {total_rows:,} rows and {total_columns:,} columns."
    )

    if missing_values > 0:

        st.warning(
            f"{missing_values:,} missing values found."
        )

    else:

        st.success("No missing values found.")

    if duplicate_rows > 0:

        st.warning(
            f"{duplicate_rows:,} duplicate records found."
        )

    else:

        st.success("No duplicate records found.")

    numeric_cols = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    if numeric_cols:

        st.markdown("### Numeric Column Analysis")

        for col in numeric_cols:

            series = df[col].dropna()

            if not series.empty:

                st.write(
                    f"**{col}** | Average: {series.mean():,.2f} | "
                    f"Maximum: {series.max():,.2f} | "
                    f"Minimum: {series.min():,.2f}"
                )

        if len(numeric_cols) >= 2:

            st.markdown("### Correlation Heatmap")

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
                font_color="#FFFFFF"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.info("No numeric columns found.")
      # ==========================================
# VISUALIZATION
# ==========================================

with tab_visualize:

    st.subheader("📈 Interactive Data Visualization")

    col1, col2 = st.columns(2)

    with col1:

        x_col = st.selectbox(
            "Select X-Axis",
            df.columns,
            key="visual_x"
        )

    with col2:

        y_options = df.select_dtypes(
            include=np.number
        ).columns.tolist()

        y_col = st.selectbox(
            "Select Y-Axis",
            y_options if y_options else df.columns,
            key="visual_y"
        )

    chart_type = st.selectbox(
        "Select Chart Type",
        [
            "Bar Chart",
            "Line Chart",
            "Scatter Plot",
            "Pie Chart",
            "Histogram",
            "Box Plot"
        ]
    )

    if st.button("Generate Chart"):

        try:

            if chart_type == "Bar Chart":

                chart_data = df.groupby(
                    x_col,
                    dropna=False
                )[y_col].sum().reset_index()

                fig = px.bar(
                    chart_data,
                    x=x_col,
                    y=y_col,
                    title=f"{y_col} by {x_col}"
                )

            elif chart_type == "Line Chart":

                fig = px.line(
                    df,
                    x=x_col,
                    y=y_col,
                    title=f"{y_col} Trend"
                )

            elif chart_type == "Scatter Plot":

                fig = px.scatter(
                    df,
                    x=x_col,
                    y=y_col,
                    title=f"{x_col} vs {y_col}"
                )

            elif chart_type == "Pie Chart":

                chart_data = df.groupby(
                    x_col,
                    dropna=False
                )[y_col].sum().reset_index()

                fig = px.pie(
                    chart_data,
                    names=x_col,
                    values=y_col,
                    title=f"{y_col} Distribution"
                )

            elif chart_type == "Histogram":

                fig = px.histogram(
                    df,
                    x=y_col,
                    title=f"{y_col} Distribution"
                )

            else:

                fig = px.box(
                    df,
                    y=y_col,
                    title=f"{y_col} Box Plot"
                )

            fig.update_layout(
                paper_bgcolor="#080B12",
                plot_bgcolor="#111827",
                font_color="#FFFFFF"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        except Exception as e:

            st.error(f"Chart Error: {e}")


# ==========================================
# TOP 10 ANALYSIS
# ==========================================

with tab_top10:

    st.subheader("🏆 Top 10 Analysis")

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    if numeric_columns:

        selected_metric = st.selectbox(
            "Select Numeric Column",
            numeric_columns,
            key="top10_metric"
        )

        selected_category = st.selectbox(
            "Select Category Column",
            df.columns,
            key="top10_category"
        )

        if st.button("Show Top 10"):

            top_data = df.groupby(
                selected_category,
                dropna=False
            )[selected_metric].sum().reset_index()

            top_data = top_data.sort_values(
                by=selected_metric,
                ascending=False
            ).head(10)

            st.dataframe(
                top_data,
                use_container_width=True
            )

            fig = px.bar(
                top_data,
                x=selected_category,
                y=selected_metric,
                title=f"Top 10 by {selected_metric}"
            )

            fig.update_layout(
                paper_bgcolor="#080B12",
                plot_bgcolor="#111827",
                font_color="#FFFFFF"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.info("No numeric columns available.")


# ==========================================
# DATA CLEANING
# ==========================================

with tab_clean:

    st.subheader("🧹 Data Cleaning Center")

    st.write("Clean your dataset and improve data quality.")

    st.markdown("### Missing Values")

    missing_report = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    st.dataframe(
        missing_report,
        use_container_width=True
    )

    st.markdown("### Duplicate Records")

    st.write(
        f"Total Duplicate Rows: {df.duplicated().sum()}"
    )

    cleaning_action = st.selectbox(
        "Select Cleaning Operation",
        [
            "Select Operation",
            "Remove Duplicate Rows",
            "Fill Missing Values with 0",
            "Fill Missing Values with Mean",
            "Fill Missing Values with Median",
            "Fill Missing Values with Mode",
            "Drop Rows with Missing Values"
        ]
    )

    if st.button("Apply Data Cleaning"):

        cleaned_df = df.copy()

        try:

            if cleaning_action == "Remove Duplicate Rows":

                cleaned_df = cleaned_df.drop_duplicates()

            elif cleaning_action == "Fill Missing Values with 0":

                cleaned_df = cleaned_df.fillna(0)

            elif cleaning_action == "Fill Missing Values with Mean":

                for col in cleaned_df.select_dtypes(
                    include=np.number
                ).columns:

                    cleaned_df[col] = cleaned_df[col].fillna(
                        cleaned_df[col].mean()
                    )

            elif cleaning_action == "Fill Missing Values with Median":

                for col in cleaned_df.select_dtypes(
                    include=np.number
                ).columns:

                    cleaned_df[col] = cleaned_df[col].fillna(
                        cleaned_df[col].median()
                    )

            elif cleaning_action == "Fill Missing Values with Mode":

                for col in cleaned_df.columns:

                    modes = cleaned_df[col].mode()

                    if not modes.empty:

                        cleaned_df[col] = cleaned_df[col].fillna(
                            modes.iloc[0]
                        )

            elif cleaning_action == "Drop Rows with Missing Values":

                cleaned_df = cleaned_df.dropna()

            else:

                st.warning("Please select a cleaning operation.")

                st.stop()

            st.session_state.data = cleaned_df.copy()

            st.success("Data Cleaning Completed Successfully!")

            st.write(
                f"Rows Before Cleaning: {len(df)}"
            )

            st.write(
                f"Rows After Cleaning: {len(cleaned_df)}"
            )

            st.dataframe(
                cleaned_df.head(100),
                use_container_width=True
            )

            csv_data = cleaned_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Download Cleaned CSV",
                data=csv_data,
                file_name="cleaned_dataset.csv",
                mime="text/csv"
            )

            st.info(
                "Refresh the page to view the updated dashboard."
            )

        except Exception as e:

            st.error(f"Cleaning Error: {e}")

    st.markdown("### Download Original Dataset")

    original_csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Dataset",
        data=original_csv,
        file_name="dataset.csv",
        mime="text/csv"
    )


# ==========================================
# LOCAL DATA QUESTION ANSWER
# ==========================================

def answer_data_question_local(question, data):

    question_lower = question.lower()

    numeric_columns = data.select_dtypes(
        include=np.number
    ).columns.tolist()

    if any(word in question_lower for word in [
        "row", "rows", "record", "records"
    ]):

        return f"Your dataset contains {len(data):,} rows."

    if any(word in question_lower for word in [
        "column", "columns"
    ]):

        return (
            "Your dataset columns are: "
            + ", ".join(data.columns.astype(str))
        )

    if any(word in question_lower for word in [
        "missing", "null", "empty"
    ]):

        return (
            "Total missing values: "
            + str(data.isnull().sum().sum())
        )

    if "duplicate" in question_lower:

        return (
            "Total duplicate rows: "
            + str(data.duplicated().sum())
        )

    if any(word in question_lower for word in [
        "average", "mean"
    ]):

        if numeric_columns:

            return data[numeric_columns].mean().to_string()

    if "maximum" in question_lower or "highest" in question_lower:

        if numeric_columns:

            return data[numeric_columns].max().to_string()

    if "minimum" in question_lower or "lowest" in question_lower:

        if numeric_columns:

            return data[numeric_columns].min().to_string()

    return (
        "I can help with rows, columns, missing values, "
        "duplicates, averages, maximum and minimum values. "
        "For advanced questions, configure Gemini API."
    )


# ==========================================
# GEMINI AI DATA ANALYSIS
# ==========================================

def answer_data_question(question, data):

    if not GEMINI_CONNECTED or client is None:

        return (
            "Gemini API is not connected.\n\n"
            + answer_data_question_local(question, data)
        )

    try:

        numeric_summary = data.describe(
            include=[np.number]
        ).to_string()

        missing_summary = data.isnull().sum().to_string()

        column_types = data.dtypes.astype(str).to_string()

        categorical_summary = ""

        categorical_columns = data.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

        for col in categorical_columns[:10]:

            categorical_summary += (
                f"\n{col}:\n"
                + data[col].value_counts(
                    dropna=False
                ).head(10).to_string()
            )

        dataset_context = f"""
DATASET INFORMATION

Total Rows: {len(data)}
Total Columns: {len(data.columns)}

COLUMN NAMES:
{list(data.columns)}

DATA TYPES:
{column_types}

MISSING VALUES:
{missing_summary}

NUMERIC SUMMARY:
{numeric_summary}

TOP CATEGORICAL VALUES:
{categorical_summary}
"""

        prompt = f"""
You are MY AI ANALYST, an intelligent data analyst.

Analyze the dataset information and answer the user's question.

Rules:
1. Give accurate and clear answers.
2. Use simple professional language.
3. Use numbers from the provided dataset summary.
4. Never invent data.
5. If information is unavailable, say so.
6. Format answers using headings and bullet points when useful.

DATASET SUMMARY:
{dataset_context}

USER QUESTION:
{question}
"""

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if response.text:

            return response.text

        return "Gemini returned an empty response."

    except Exception as e:

        return (
            "Gemini API Error: "
            + str(e)
            + "\n\nLocal Analysis:\n"
            + answer_data_question_local(question, data)
        )


# ==========================================
# AI CHATBOT
# ==========================================

with tab_chat:

    st.subheader("🤖 MY AI ANALYST CHATBOT")

    st.write(
        "Ask questions about your uploaded dataset."
    )

    if GEMINI_CONNECTED:

        st.success("🟢 Gemini AI Connected")

    else:

        st.warning(
            "🟠 Gemini unavailable. Local analysis is active."
        )

    st.markdown("### Suggested Questions")

    suggestions = [
        "How many rows are in my dataset?",
        "Which columns have missing values?",
        "Show me the average of numeric columns.",
        "Are there duplicate records?",
        "Give me an overview of my dataset."
    ]

    cols = st.columns(2)

    for i, suggestion in enumerate(suggestions):

        with cols[i % 2]:

            if st.button(
                suggestion,
                key=f"suggestion_{i}"
            ):

                answer = answer_data_question(
                    suggestion,
                    df
                )

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": suggestion
                })

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

    st.markdown("---")

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    user_question = st.chat_input(
        "Ask anything about your dataset..."
    )

    if user_question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):

            st.markdown(user_question)

        with st.chat_message("assistant"):

            with st.spinner("Analyzing your data..."):

                answer = answer_data_question(
                    user_question,
                    df
                )

            st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("🗑️ Clear Chat History"):

        st.session_state.chat_history = []

        st.rerun()


# ==========================================
# ABOUT
# ==========================================

with tab_about:

    st.subheader("ℹ️ About MY AI ANALYST")

    st.markdown("""
    ## ⚡ MY AI ANALYST

    MY AI ANALYST is an intelligent data analysis
    dashboard designed to make data analysis easier.

    ### Features

    - CSV and Excel Upload
    - Automatic Data Overview
    - Smart Insights
    - Interactive Charts
    - Top 10 Analysis
    - Correlation Heatmap
    - Data Cleaning
    - AI-Powered Data Chatbot
    - Gemini API Integration

    ### Technology Stack

    - Python
    - Streamlit
    - Pandas
    - NumPy
    - Plotly
    - Google Gemini AI
    """)

    st.success(
        "Created by Kailash Chandra"
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#00FFB3;">
        <h4>⚡ MY AI ANALYST</h4>
        <p>Your Intelligent Data Analysis Dashboard</p>
        <p>Created by Kailash Chandra</p>
        <p>Version 3.0</p>
    </div>
    """,
    unsafe_allow_html=True
)
