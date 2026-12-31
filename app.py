import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from google import genai
import duckdb
import re

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="MY AI ANALYST",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# GEMINI API CONNECTION
# ==========================================

GEMINI_MODEL = "gemini-3.5-flash-lite"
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
# SESSION STATE
# ==========================================

if "data" not in st.session_state:
    st.session_state.data = None

if "uploaded_key" not in st.session_state:
    st.session_state.uploaded_key = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
# ==========================================
# SQL DATABASE SESSION
# ==========================================

if "sql_connection" not in st.session_state:
    st.session_state.sql_connection = duckdb.connect(":memory:")

if "sql_history" not in st.session_state:
    st.session_state.sql_history = []

if "sql_tables" not in st.session_state:
    st.session_state.sql_tables = []    

# ==========================================
# NEON DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #080B12;
    color: white;
}

h1, h2, h3, h4, p, label {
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
    border-radius: 8px;
    font-weight: bold;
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
# CONTROL PANEL
# ==========================================

st.sidebar.title("⚡ CONTROL PANEL")

uploaded_file = st.sidebar.file_uploader(
    "Upload Your Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    try:
        upload_key = f"{uploaded_file.name}_{uploaded_file.size}"

        if st.session_state.uploaded_key != upload_key:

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

        st.sidebar.success("Dataset Uploaded Successfully!")

    except Exception as e:
        st.sidebar.error(f"File Error: {e}")

# ==========================================
# GEMINI API TEST
# ==========================================

st.sidebar.markdown("---")
st.sidebar.subheader("🤖 Gemini AI Connection")

if GEMINI_CONNECTED:
    st.sidebar.success("API Key Detected")
else:
    st.sidebar.warning("API Key Not Detected")

if st.sidebar.button("🔌 Test Gemini API"):

    if not GEMINI_CONNECTED or client is None:

        st.sidebar.error(
            "API key not found. Check Streamlit Secrets."
        )

    else:

        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents="Reply with exactly: Gemini API connected successfully."
            )

            if response.text:
                st.sidebar.success("✅ Gemini API Connected!")
                st.sidebar.caption(response.text)

            else:
                st.sidebar.warning("API returned no text.")

        except Exception as e:
            st.sidebar.error("❌ Gemini API Test Failed")
            st.sidebar.caption(str(e))

# ==========================================
# CHECK DATA
# ==========================================

if st.session_state.data is None:

    st.info("Upload a CSV or Excel file to begin.")

    st.markdown("""
    ### Dashboard Features

    - Automatic Data Analysis
    - Smart Insights
    - Interactive Visualization
    - Top 10 Analysis
    - Correlation Heatmap
    - Data Cleaning
    - Gemini AI Chatbot
    - Excel and CSV Analysis
    """)

    st.stop()

df = st.session_state.data.copy()

if df.empty:
    st.warning("Dataset is empty.")
    st.stop()

# ==========================================
# DASHBOARD OVERVIEW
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

tab_overview, tab_insights, tab_visualize, tab_top10, tab_clean, tab_chat, tab_sql, tab_quality, tab_premium, tab_about = st.tabs([
    "📋 Data Overview",
    "🧠 Smart Insights",
    "📈 Visualization",
    "🏆 Top 10 Analysis",
    "🧹 Data Cleaning",
    "🤖 AI Data Chatbot",
    "💻 SQL Studio",
    "🛡️ Data Quality",
    "💎 Premium Analytics",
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
        st.warning(f"{missing_values:,} missing values found.")
    else:
        st.success("No missing values found.")

    if duplicate_rows > 0:
        st.warning(f"{duplicate_rows:,} duplicate rows found.")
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
                color_continuous_scale="Viridis",
                title="Feature Correlation Heatmap"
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

    st.subheader("⚡ Interactive Visualization")

    all_columns = df.columns.tolist()

    numeric_cols = df.select_dtypes(
        include=np.number
    ).columns.tolist()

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
                c for c in numeric_cols if c != x_col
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
                    title=f"{y_col} by {x_col}"
                )

            else:
                st.warning("Select different X and Y columns.")

        else:
            st.warning("No numeric columns found.")

    elif chart_type == "Line Chart":

        if numeric_cols:

            x_col = st.selectbox(
                "Select X Axis",
                all_columns,
                key="line_x"
            )

            available_y = [
                c for c in numeric_cols if c != x_col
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
                    markers=True
                )

            else:
                st.warning("Select different X and Y columns.")

        else:
            st.warning("No numeric columns found.")

    elif chart_type == "Pie Chart":

        category_col = st.selectbox(
            "Select Category",
            all_columns,
            key="pie_category"
        )

        pie_data = (
            df[category_col]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(10)
            .reset_index()
        )

        pie_data.columns = [category_col, "Count"]

        fig = px.pie(
            pie_data,
            names=category_col,
            values="Count"
        )

    elif chart_type == "Scatter Plot":

        if len(numeric_cols) >= 2:

            x_col = st.selectbox(
                "Select X Axis",
                numeric_cols,
                key="scatter_x"
            )

            available_y = [
                c for c in numeric_cols if c != x_col
            ]

            y_col = st.selectbox(
                "Select Y Axis",
                available_y,
                key="scatter_y"
            )

            fig = px.scatter(
                df,
                x=x_col,
                y=y_col
            )

        else:
            st.warning("Scatter Plot needs two numeric columns.")

    elif chart_type == "Histogram":

        if numeric_cols:

            x_col = st.selectbox(
                "Select Numeric Column",
                numeric_cols,
                key="hist_x"
            )

            fig = px.histogram(
                df,
                x=x_col
            )

        else:
            st.warning("No numeric columns found.")

    elif chart_type == "Box Plot":

        if numeric_cols:

            x_col = st.selectbox(
                "Select Numeric Column",
                numeric_cols,
                key="box_x"
            )

            fig = px.box(
                df,
                y=x_col
            )

        else:
            st.warning("No numeric columns found.")

    if fig is not None:

        fig.update_layout(
            paper_bgcolor="#080B12",
            plot_bgcolor="#111827",
            font_color="#FFFFFF",
            title_font_color="#00FFB3"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# ==========================================
# TOP 10 ANALYSIS
# ==========================================

with tab_top10:

    st.subheader("🏆 Top 10 Records Analysis")

    numeric_cols = df.select_dtypes(
        include=np.number
    ).columns.tolist()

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

        st.dataframe(
            top_data,
            use_container_width=True
        )

        fig = px.bar(
            top_data,
            x=top_data.index.astype(str),
            y=selected_col,
            title=f"{sort_order} - {selected_col}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.warning("No numeric columns available.")

# ==========================================
# DATA CLEANING
# ==========================================

with tab_clean:

    st.subheader("🧹 Data Cleaning Center")

    st.write("Current Dataset:", df.shape)

    st.markdown("### Missing Values")

    missing_df = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Missing Values": df.isnull().sum().values
    })

    st.dataframe(
        missing_df,
        use_container_width=True
    )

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

        if fill_method in ["Mean", "Median"]:

            if not pd.api.types.is_numeric_dtype(
                cleaned_df[missing_col]
            ):
                st.error("Mean and Median work only with numeric columns.")

            else:

                fill_value = (
                    cleaned_df[missing_col].mean()
                    if fill_method == "Mean"
                    else cleaned_df[missing_col].median()
                )

                cleaned_df[missing_col] = cleaned_df[
                    missing_col
                ].fillna(fill_value)

                st.session_state.data = cleaned_df.copy()

                st.success("Missing values cleaned successfully.")

                st.rerun()

        elif fill_method == "Mode":

            modes = cleaned_df[missing_col].mode()

            if not modes.empty:

                cleaned_df[missing_col] = cleaned_df[
                    missing_col
                ].fillna(modes.iloc[0])

                st.session_state.data = cleaned_df.copy()

                st.success("Missing values cleaned successfully.")

                st.rerun()

        else:

            cleaned_df[missing_col] = cleaned_df[
                missing_col
            ].fillna(0)

            st.session_state.data = cleaned_df.copy()

            st.success("Missing values cleaned successfully.")

            st.rerun()

    st.markdown("### Download Cleaned Dataset")

    csv_data = df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="⬇️ Download Cleaned CSV",
        data=csv_data,
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )

# ==========================================
# LOCAL DATA ASSISTANT
# ==========================================

def local_answer(question, data):

    q = question.lower()

    numeric_cols = data.select_dtypes(
        include=np.number
    ).columns.tolist()

    if "row" in q or "records" in q:
        return f"Total rows: {len(data):,}"

    if "column" in q:
        return f"Columns: {', '.join(map(str, data.columns))}"

    if "missing" in q or "null" in q:
        return f"Missing values: {data.isnull().sum().sum():,}"

    if "duplicate" in q:
        return f"Duplicate rows: {data.duplicated().sum():,}"

    if "summary" in q or "overview" in q:
        return (
            f"Rows: {len(data):,}\n\n"
            f"Columns: {len(data.columns)}\n\n"
            f"Missing Values: {data.isnull().sum().sum():,}\n\n"
            f"Duplicates: {data.duplicated().sum():,}"
        )

    matched = next(
        (c for c in data.columns if str(c).lower() in q),
        None
    )

    if matched in numeric_cols:

        series = data[matched].dropna()

        if "average" in q or "mean" in q:
            return f"Average {matched}: {series.mean():,.2f}"

        if "highest" in q or "maximum" in q:
            return f"Maximum {matched}: {series.max():,.2f}"

        if "lowest" in q or "minimum" in q:
            return f"Minimum {matched}: {series.min():,.2f}"

        if "total" in q or "sum" in q:
            return f"Total {matched}: {series.sum():,.2f}"

    return "Please configure Gemini API for advanced AI answers."

# ==========================================
# GEMINI DATASET CONTEXT
# ==========================================

def build_dataset_context(data):

    numeric_cols = data.select_dtypes(
        include=np.number
    ).columns.tolist()

    context = {
        "rows": len(data),
        "columns": list(map(str, data.columns)),
        "data_types": {
            str(c): str(data[c].dtype)
            for c in data.columns
        },
        "missing_values": {
            str(c): int(data[c].isnull().sum())
            for c in data.columns
        },
        "duplicates": int(data.duplicated().sum())
    }

    if numeric_cols:
        context["numeric_summary"] = (
            data[numeric_cols]
            .describe()
            .round(2)
            .to_dict()
        )

    categorical_cols = data.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    context["categories"] = {}

    for col in categorical_cols[:15]:

        context["categories"][str(col)] = (
            data[col]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(8)
            .to_dict()
        )

    return context

# ==========================================
# GEMINI AI ANSWER
# ==========================================

def answer_data_question(question, data):

    if not GEMINI_CONNECTED or client is None:
        return local_answer(question, data)

    try:

        context = build_dataset_context(data)

        prompt = f"""
You are MY AI ANALYST, an expert data analyst.

Analyze the dataset context and answer the user's question.

Be accurate, helpful and clear.
Use headings and bullet points.
Never invent numbers.
If the data is insufficient, explain why.

DATASET CONTEXT:
{context}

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
            "Gemini API Error:\n\n"
            f"{str(e)}\n\n"
            "Please check API key, model availability and quota."
        )

# ==========================================
# AI DATA CHATBOT
# ==========================================

with tab_chat:

    st.subheader("🤖 MY AI DATA ASSISTANT")

    st.caption(
        "Ask questions about your uploaded dataset."
    )

    if GEMINI_CONNECTED:
        st.success("Gemini AI is configured.")
    else:
        st.warning("Gemini is not configured. Local assistant is active.")

    st.info(
        "Privacy: Dataset column names and aggregate summaries are sent "
        "to Gemini, not the full raw dataset rows. Your question is also sent."
    )

    st.markdown("### 💡 Suggested Questions")

    suggestions = [
        "Give me a dataset overview",
        "What are the important insights?",
        "Show missing values",
        "How many duplicate rows?",
        "Analyze numeric columns",
        "Summarize sales performance",
        "Which categories appear most often?",
        "What should I clean in this dataset?"
    ]

    cols = st.columns(4)

    for i, suggestion in enumerate(suggestions):

        with cols[i % 4]:

            if st.button(
                suggestion,
                key=f"suggestion_{i}"
            ):

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": suggestion
                })

                response = answer_data_question(
                    suggestion,
                    df
                )

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response
                })

                st.rerun()

    st.markdown("---")

    for item in st.session_state.chat_history:

        with st.chat_message(item["role"]):
            st.markdown(item["content"])

    prompt = st.chat_input(
        "Ask anything about your uploaded dataset..."
    )

    if prompt:

        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })

        response = answer_data_question(
            prompt,
            df
        )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    if st.button("🗑️ Clear Chat History"):

        st.session_state.chat_history = []

        st.rerun()

# ==========================================
# ABOUT
# ==========================================
# ==========================================
# 🛡️ DATA QUALITY & ANOMALY DETECTION
# ==========================================

with tab_quality:

    st.subheader("🛡️ Data Quality & Anomaly Detection Center")

    st.caption(
        "Analyze dataset quality, detect unusual values "
        "and discover data problems."
    )

    # --------------------------------------
    # DATA QUALITY SCORE
    # --------------------------------------

    total_cells = df.shape[0] * df.shape[1]

    missing_count = int(df.isnull().sum().sum())

    duplicate_count = int(df.duplicated().sum())

    missing_penalty = (
        (missing_count / total_cells) * 50
        if total_cells > 0 else 0
    )

    duplicate_penalty = (
        (duplicate_count / len(df)) * 30
        if len(df) > 0 else 0
    )

    quality_score = max(
        0,
        round(100 - missing_penalty - duplicate_penalty)
    )

    if quality_score >= 90:
        quality_status = "Excellent"
    elif quality_score >= 75:
        quality_status = "Good"
    elif quality_score >= 50:
        quality_status = "Needs Improvement"
    else:
        quality_status = "Poor"

    st.markdown("### ⭐ Overall Data Quality Score")

    score_col1, score_col2 = st.columns(2)

    with score_col1:
        st.metric(
            "Data Quality Score",
            f"{quality_score}/100"
        )

    with score_col2:
        st.metric(
            "Quality Status",
            quality_status
        )

    st.progress(quality_score / 100)

    st.markdown("---")

    # --------------------------------------
    # DATA QUALITY KPIs
    # --------------------------------------

    st.markdown("### 📊 Data Quality Overview")

    q1, q2, q3, q4 = st.columns(4)

    q1.metric("Total Rows", f"{len(df):,}")

    q2.metric("Missing Values", f"{missing_count:,}")

    q3.metric("Duplicate Rows", f"{duplicate_count:,}")

    q4.metric(
        "Complete Cells",
        f"{total_cells - missing_count:,}"
    )

    st.markdown("---")

    # --------------------------------------
    # MISSING VALUES DETECTOR
    # --------------------------------------

    st.markdown("### 🔍 Missing Values Detection")

    missing_analysis = pd.DataFrame({
        "Column": df.columns.astype(str),
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    missing_analysis = missing_analysis.sort_values(
        "Missing Percentage",
        ascending=False
    )

    st.dataframe(
        missing_analysis,
        use_container_width=True
    )

    # --------------------------------------
    # DUPLICATE DETECTOR
    # --------------------------------------

    st.markdown("### 📑 Duplicate Records Detection")

    if duplicate_count > 0:

        st.warning(
            f"{duplicate_count:,} duplicate rows detected."
        )

        duplicates = df[df.duplicated(keep=False)]

        st.dataframe(
            duplicates.head(100),
            use_container_width=True
        )

    else:

        st.success("No duplicate rows detected.")

    st.markdown("---")

    # --------------------------------------
    # OUTLIER DETECTION
    # --------------------------------------

    st.markdown("### 🚨 Numeric Outlier Detection")

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    if numeric_columns:

        selected_outlier_col = st.selectbox(
            "Select Numeric Column",
            numeric_columns,
            key="quality_outlier_column"
        )

        values = df[selected_outlier_col].dropna()

        if len(values) >= 4:

            q1_value = values.quantile(0.25)

            q3_value = values.quantile(0.75)

            iqr = q3_value - q1_value

            lower_limit = q1_value - 1.5 * iqr

            upper_limit = q3_value + 1.5 * iqr

            outliers = df[
                (df[selected_outlier_col] < lower_limit) |
                (df[selected_outlier_col] > upper_limit)
            ]

            st.metric(
                "Potential Outliers",
                f"{len(outliers):,}"
            )

            st.write(
                f"Lower Limit: {lower_limit:,.2f}"
            )

            st.write(
                f"Upper Limit: {upper_limit:,.2f}"
            )

            if not outliers.empty:

                st.warning(
                    "Potential unusual values detected."
                )

                st.dataframe(
                    outliers.head(100),
                    use_container_width=True
                )

            else:

                st.success(
                    "No outliers detected using the IQR method."
                )

        else:

            st.info(
                "At least 4 numeric values are required."
            )

    else:

        st.info("No numeric columns available.")

    st.markdown("---")

    # --------------------------------------
    # CLEANING RECOMMENDATIONS
    # --------------------------------------

    st.markdown("### 💡 Smart Cleaning Recommendations")

    if missing_count > 0:

        st.warning(
            "Missing values found. Consider using Mean, "
            "Median or Mode imputation where appropriate."
        )

    if duplicate_count > 0:

        st.warning(
            "Duplicate records found. Review them before removal."
        )

    if missing_count == 0 and duplicate_count == 0:

        st.success(
            "No missing values or duplicate rows found."
        )

    if numeric_columns:

        st.info(
            "Review potential outliers before removing or modifying values."
        )

    st.markdown("---")

    # --------------------------------------
    # DOWNLOAD QUALITY REPORT
    # --------------------------------------

    st.markdown("### 📥 Download Data Quality Report")

    report_df = missing_analysis.copy()

    report_csv = report_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "⬇️ Download Quality Report",
        data=report_csv,
        file_name="data_quality_report.csv",
        mime="text/csv"
    )

    st.success(
        "🛡️ Data Quality Analysis Completed Successfully!"
    )
with tab_about:

    st.subheader("⚡ MY AI ANALYST")

    st.markdown("""
    **Your Intelligent Data Analysis Dashboard**

    Analyse datasets, generate insights, create charts,
    clean data and ask questions using AI.
    """)

    st.markdown("### Ownership & Credits")

    st.success("Created by Kailash Chandra")

    st.write(
        "**Technology:** Python • Streamlit • Pandas • NumPy • Plotly • Gemini AI"
    )

    st.write("**Version:** 3.1")

# ==========================================
# 💻 SQL STUDIO
# ==========================================

with tab_sql:

    st.subheader("💻 MY AI ANALYST - SQL STUDIO")

    st.caption(
        "Professional SQL Query Editor powered by DuckDB"
    )

    con = st.session_state.sql_connection

    # --------------------------------------
    # SQL DATABASE INFORMATION
    # --------------------------------------

    st.markdown("### 📊 Database Overview")

    tables = con.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'main'
        ORDER BY table_name
    """).fetchdf()

    total_tables = len(tables)

    c1, c2, c3 = st.columns(3)

    c1.metric("Database", "DuckDB")
    c2.metric("SQL Tables", total_tables)
    c3.metric("Query History", len(st.session_state.sql_history))

    st.markdown("---")

    # --------------------------------------
    # OPTIONAL DATA IMPORT
    # --------------------------------------

    st.markdown("### 📥 Import Dataset to SQL")

    st.info(
        "CSV/Excel import is optional. "
        "No dataset will be imported automatically."
    )

    import_name = st.text_input(
        "Enter SQL Table Name",
        value="my_dataset",
        key="sql_import_name"
    )

    if st.button("📥 Import Uploaded Dataset to SQL"):

        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", import_name):

            st.error("Invalid SQL table name.")

        elif df is None or df.empty:

            st.error("Please upload a valid dataset first.")

        else:

            try:

                con = st.session_state.sql_connection

                con.register(
                    "uploaded_dataframe",
                    df.copy()
                )

                con.execute(
                    f'CREATE OR REPLACE TABLE "{import_name}" '
                    'AS SELECT * FROM uploaded_dataframe'
                )

                con.unregister("uploaded_dataframe")

                st.success(
                    f"Successfully imported {len(df):,} rows "
                    f"into SQL table '{import_name}'."
                )

                st.rerun()

            except Exception as e:

                st.error(f"SQL Import Error: {e}")

    st.markdown("---")
    # --------------------------------------
    # SQL TABLE EXPLORER
    # --------------------------------------

    st.markdown("### 🗂️ SQL Table Explorer")

    tables = con.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'main'
        ORDER BY table_name
    """).fetchdf()

    if not tables.empty:

        selected_table = st.selectbox(
            "Select SQL Table",
            tables["table_name"].tolist()
        )

        if st.button("👁️ Preview Selected Table"):

            try:

                quoted_table = '"' + selected_table.replace('"', '""') + '"'

                preview = con.execute(
                    f"SELECT * FROM {quoted_table} LIMIT 100"
                ).fetchdf()

                st.dataframe(
                    preview,
                    use_container_width=True
                )

            except Exception as e:

                st.error(str(e))

        if st.button("🗑️ Drop Selected Table"):

            try:

                quoted_table = '"' + selected_table.replace('"', '""') + '"'

                con.execute(
                    f"DROP TABLE {quoted_table}"
                )

                st.success("Table deleted successfully.")

                st.rerun()

            except Exception as e:

                st.error(str(e))

    else:

        st.info(
            "No SQL tables available. Import a dataset or create "
            "a table using SQL."
        )

    st.markdown("---")
    # --------------------------------------
    # 🤖 SQL AI ASSISTANT
    # --------------------------------------

    st.markdown("### 🤖 SQL AI Assistant")

    st.caption(
        "Ask questions in simple English and let AI generate SQL queries."
    )

    ai_question = st.text_input(
        "💬 What do you want to find from your SQL database?",
        placeholder="Example: Show top 10 customers by total sales",
        key="sql_ai_question"
    )

    if st.button("✨ Generate SQL with AI"):

        if not GEMINI_CONNECTED or client is None:

            st.error(
                "Gemini AI is not connected. Please check your API key."
            )

        elif not ai_question.strip():

            st.warning("Please enter your question first.")

        elif total_tables == 0:

            st.warning(
                "No SQL tables available. First import a CSV/Excel "
                "dataset using the optional import button."
            )

        else:

            try:

                schema_df = con.execute("""
                    SELECT
                        table_name,
                        column_name,
                        data_type
                    FROM information_schema.columns
                    WHERE table_schema = 'main'
                    ORDER BY table_name, ordinal_position
                """).fetchdf()

                schema_text = schema_df.to_string(index=False)

                prompt = f"""
You are an expert DuckDB SQL developer.

DATABASE SCHEMA:
{schema_text}

USER QUESTION:
{ai_question}

RULES:
1. Generate only one DuckDB SQL query.
2. Use only existing table and column names.
3. Only generate SELECT or WITH queries.
4. Never generate DROP, DELETE, UPDATE, INSERT,
   ALTER, CREATE, or other modification commands.
5. Do not invent table names or column names.
6. Do not execute the query.
7. Return only SQL code without explanations.
8. If the question cannot be answered using this schema,
   return: -- INSUFFICIENT_SCHEMA
"""

                response = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt
                )

                generated_sql = response.text.strip()

                generated_sql = re.sub(
                    r"^```(?:sql)?\s*",
                    "",
                    generated_sql,
                    flags=re.IGNORECASE
                )

                generated_sql = re.sub(
                    r"\s*```$",
                    "",
                    generated_sql
                ).strip()

                if generated_sql.startswith("-- INSUFFICIENT_SCHEMA"):

                    st.warning(
                        "AI cannot answer this question using the "
                        "available database tables."
                    )

                elif not re.match(
                    r"^(SELECT|WITH)\b",
                    generated_sql,
                    flags=re.IGNORECASE
                ):

                    st.error(
                        "AI returned an invalid or unsafe SQL query."
                    )

                elif ";" in generated_sql.rstrip(";"):

                    st.error(
                        "AI generated multiple SQL statements. "
                        "Please try again."
                    )

                else:

                    st.session_state["sql_editor"] = generated_sql

                    st.success(
                        "SQL query generated successfully! "
                        "Review it in the SQL Editor below."
                    )

                    st.rerun()

            except Exception as e:

                st.error(f"AI SQL Generation Error: {e}")

    st.markdown("---")
    # --------------------------------------
    # SQL QUERY EDITOR
    # --------------------------------------

    st.markdown("### ⌨️ SQL Query Editor")

    st.caption(
        "Write and execute SQL queries below."
    )

    default_query = """-- Welcome to MY AI ANALYST SQL STUDIO

-- View all tables
SHOW TABLES;

-- Example after importing a dataset:
-- SELECT * FROM my_dataset LIMIT 10;
"""

    sql_query = st.text_area(
        "SQL Editor",
        value=default_query,
        height=250,
        key="sql_editor"
    )

    if st.button("▶️ RUN SQL QUERY", type="primary"):

        try:

            query = sql_query.strip()

            if not query:

                st.warning("Please enter a SQL query.")

            elif ";" in query.rstrip(";"):

                st.warning(
                    "Please execute one SQL statement at a time."
                )

            else:

                result = con.execute(query)

                st.session_state.sql_history.append({
                    "query": query,
                    "status": "Success"
                })

                if result.description:

                    result_df = result.fetchdf()

                    st.success(
                        f"Query executed successfully! "
                        f"{len(result_df):,} rows returned."
                    )

                    st.markdown("### 📊 Query Results")

                    st.dataframe(
                        result_df,
                        use_container_width=True
                    )

                    csv_result = result_df.to_csv(
                        index=False
                    ).encode("utf-8-sig")

                    st.download_button(
                        "⬇️ Download SQL Results",
                        data=csv_result,
                        file_name="sql_results.csv",
                        mime="text/csv"
                    )

                else:

                    st.success(
                        "SQL command executed successfully!"
                    )

                st.rerun()

        except Exception as e:

            st.session_state.sql_history.append({
                "query": sql_query,
                "status": f"Error: {str(e)}"
            })

            st.error(f"SQL Error: {e}")

    st.markdown("---")

    # --------------------------------------
    # SQL COMMAND REFERENCE
    # --------------------------------------

    st.markdown("### 📚 SQL Command Library")

    with st.expander("Basic SQL Commands"):

        st.code("""
SELECT * FROM my_dataset;

SELECT * FROM my_dataset LIMIT 10;

SELECT DISTINCT column_name
FROM my_dataset;

SELECT COUNT(*)
FROM my_dataset;
""", language="sql")

    with st.expander("Filtering and Sorting"):

        st.code("""
SELECT *
FROM my_dataset
WHERE column_name = 'Value';

SELECT *
FROM my_dataset
ORDER BY column_name DESC;

SELECT *
FROM my_dataset
WHERE column_name IS NOT NULL;
""", language="sql")

    with st.expander("GROUP BY and HAVING"):

        st.code("""
SELECT category, COUNT(*)
FROM my_dataset
GROUP BY category;

SELECT category, SUM(sales)
FROM my_dataset
GROUP BY category
HAVING SUM(sales) > 1000;
""", language="sql")

    with st.expander("JOIN Operations"):

        st.code("""
SELECT *
FROM table_a
INNER JOIN table_b
ON table_a.id = table_b.id;

SELECT *
FROM table_a
LEFT JOIN table_b
ON table_a.id = table_b.id;

SELECT *
FROM table_a
RIGHT JOIN table_b
ON table_a.id = table_b.id;

SELECT *
FROM table_a
FULL OUTER JOIN table_b
ON table_a.id = table_b.id;
""", language="sql")

    with st.expander("Subqueries and CTEs"):

        st.code("""
SELECT *
FROM my_dataset
WHERE sales > (
    SELECT AVG(sales)
    FROM my_dataset
);

WITH sales_summary AS (
    SELECT category, SUM(sales) AS total_sales
    FROM my_dataset
    GROUP BY category
)
SELECT *
FROM sales_summary;
""", language="sql")

    with st.expander("Window Functions"):

        st.code("""
SELECT
    *,
    ROW_NUMBER() OVER (
        ORDER BY sales DESC
    ) AS ranking
FROM my_dataset;

SELECT
    *,
    RANK() OVER (
        ORDER BY sales DESC
    ) AS sales_rank
FROM my_dataset;
""", language="sql")

    with st.expander("Table Management"):

        st.code("""
CREATE TABLE employees (
    id INTEGER,
    name VARCHAR,
    salary DOUBLE
);

INSERT INTO employees
VALUES (1, 'John', 50000);

UPDATE employees
SET salary = 60000
WHERE id = 1;

DELETE FROM employees
WHERE id = 1;

ALTER TABLE employees
ADD COLUMN department VARCHAR;

DROP TABLE employees;
""", language="sql")

    st.markdown("---")

    # --------------------------------------
    # QUERY HISTORY
    # --------------------------------------

   

    st.markdown("### 🕒 SQL Query History")

    if st.session_state.sql_history:

        for i, item in enumerate(
            reversed(st.session_state.sql_history)
        ):

            with st.expander(
                f"{item['status']} | Query {len(st.session_state.sql_history)-i}"
            ):

                st.code(
                    item["query"],
                    language="sql"
                )

    else:

        st.info("No SQL queries executed yet.")

    if st.button("🗑️ Clear SQL History"):

        st.session_state.sql_history = []

        st.rerun()

    st.markdown("---")

    st.success(
        "⚡ MY AI ANALYST SQL STUDIO | Powered by DuckDB"
    )
# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    "<center style='color:#00FFB3;'>"
    "⚡ MY AI ANALYST | Created by Kailash Chandra | V3.1"
    "</center>",
    unsafe_allow_html=True
)
