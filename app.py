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

tab_overview, tab_insights, tab_visualize, tab_top10, tab_clean, tab_chat, tab_sql, tab_about = st.tabs([
    "📋 Data Overview",
    "🧠 Smart Insights",
    "📈 Visualization",
    "🏆 Top 10 Analysis",
    "🧹 Data Cleaning",
    "🤖 AI Data Chatbot",
    "💻 SQL Studio",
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
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    "<center style='color:#00FFB3;'>"
    "⚡ MY AI ANALYST | Created by Kailash Chandra | V3.1"
    "</center>",
    unsafe_allow_html=True
)
