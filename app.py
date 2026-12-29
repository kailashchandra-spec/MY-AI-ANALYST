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

GEMINI_CONNECTED = False
client = None

try:
    api_key = st.secrets["GEMINI_API_KEY"]

    if api_key:
        client = genai.Client(api_key=api_key)
        GEMINI_CONNECTED = True

except Exception:
    GEMINI_CONNECTED = False

# ==========================================
# OLD WEBSITE CODE STARTS BELOW
# ==========================================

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

        st.sidebar.success("Dataset Uploaded Successfully!")

    except Exception as e:
        st.sidebar.error(f"File Error: {e}")


# ==========================================
# CHECK DATA
# ==========================================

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
    - AI-style Data Chatbot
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

    st.dataframe(info_df, use_container_width=True)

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
        st.warning(f"{duplicate_rows:,} duplicate records found.")
    else:
        st.success("No duplicate records found.")

    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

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

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No numeric columns found.")


# ==========================================
# VISUALIZATION
# ==========================================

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

                chart_data = (
                    df.groupby(
                        x_col,
                        dropna=False,
                        as_index=False
                    )[y_col].sum()
                )

                fig = px.bar(
                    chart_data,
                    x=x_col,
                    y=y_col,
                    color_discrete_sequence=["#00FFB3"],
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
                    color_discrete_sequence=["#00D9FF"]
                )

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
            values="Count",
            color_discrete_sequence=[
                "#FF00E6",
                "#A855F7",
                "#00FFB3",
                "#00D9FF",
                "#FFFF00"
            ]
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
                color_discrete_sequence=["#FF00E6"]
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
                x=x_col,
                color_discrete_sequence=["#FFFF00"]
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
                y=x_col,
                color_discrete_sequence=["#00D9FF"]
            )

        else:
            st.warning("No numeric columns found.")

    if fig is not None:

        fig.update_layout(
            paper_bgcolor="#080B12",
            plot_bgcolor="#111827",
            font_color="#FFFFFF",
            title_font_color="#00FFB3",
            title_font_size=22,
            xaxis=dict(gridcolor="#253044"),
            yaxis=dict(gridcolor="#253044")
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
            font_color="#FFFFFF"
        )

        st.plotly_chart(fig, use_container_width=True)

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

        if fill_method in ["Mean", "Median"]:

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

    csv_data = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="⬇️ Download Cleaned CSV",
        data=csv_data,
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )


# ==========================================
# 🤖 ADVANCED DATA CHATBOT
# ==========================================

def answer_data_question(question, data):

    q = question.lower().strip()

    if not q:
        return "Please enter a question."

    numeric_cols = data.select_dtypes(include=np.number).columns.tolist()

    columns = [str(c) for c in data.columns]

    # ROW COUNT

    if any(word in q for word in ["rows", "records", "row count", "kitni rows"]):
        return f"Your dataset contains **{len(data):,} rows**."

    # COLUMN COUNT

    if any(word in q for word in ["columns", "column count", "kitne columns"]):
        return f"Your dataset contains **{len(columns)} columns**: {', '.join(columns)}"

    # MISSING VALUES

    if any(word in q for word in ["missing", "null", "blank", "empty"]):

        total = int(data.isnull().sum().sum())

        details = data.isnull().sum()

        result = f"### Missing Values: {total:,}\n\n"

        for col, value in details.items():

            if value > 0:
                result += f"- **{col}:** {value:,}\n"

        return result

    # DUPLICATES

    if any(word in q for word in ["duplicate", "duplicates"]):

        count = int(data.duplicated().sum())

        return f"Your dataset contains **{count:,} duplicate rows**."

    # TOP PRODUCTS / VALUES

    if any(word in q for word in ["top 5", "top five", "top 10", "highest 10"]):

        col = next(
            (c for c in numeric_cols if c.lower() in q),
            None
        )

        if col:

            top = data.nlargest(10, col)

            return (
                f"### Top 10 values in {col}\n\n"
                + top.to_string(index=False)
            )

    # GROUP ANALYSIS

    if any(word in q for word in ["region wise", "category wise", "group by", "by region", "by category"]):

        category_col = next(
            (
                c for c in columns
                if c.lower() in q and c not in numeric_cols
            ),
            None
        )

        numeric_col = next(
            (
                c for c in numeric_cols
                if c.lower() in q
            ),
            None
        )

        if category_col and numeric_col:

            grouped = (
                data.groupby(category_col)[numeric_col]
                .sum()
                .sort_values(ascending=False)
            )

            return (
                f"### {numeric_col} by {category_col}\n\n"
                + grouped.to_string()
            )

        return "Please mention a category column and a numeric column. Example: Sales by Region."

    # COLUMN MATCHING

    matched = next(
        (
            c for c in columns
            if c.lower() in q
        ),
        None
    )

    # NUMERIC ANALYSIS

    if matched and matched in numeric_cols:

        series = data[matched].dropna()

        if series.empty:
            return f"No valid numeric data found in {matched}."

        if any(word in q for word in ["average", "mean", "avg"]):

            return f"Average of **{matched}** is **{series.mean():,.2f}**."

        if "median" in q:

            return f"Median of **{matched}** is **{series.median():,.2f}**."

        if any(word in q for word in ["maximum", "highest", "max"]):

            return f"Maximum **{matched}** is **{series.max():,.2f}**."

        if any(word in q for word in ["minimum", "lowest", "min"]):

            return f"Minimum **{matched}** is **{series.min():,.2f}**."

        if any(word in q for word in ["total", "sum"]):

            return f"Total **{matched}** is **{series.sum():,.2f}**."

        return (
            f"### Statistics: {matched}\n\n"
            f"- Total: {series.sum():,.2f}\n"
            f"- Average: {series.mean():,.2f}\n"
            f"- Median: {series.median():,.2f}\n"
            f"- Maximum: {series.max():,.2f}\n"
            f"- Minimum: {series.min():,.2f}"
        )

    # CATEGORY ANALYSIS

    if matched:

        counts = data[matched].value_counts(dropna=False).head(10)

        return (
            f"### Top values in {matched}\n\n"
            + counts.to_string()
        )

    # GENERAL SUMMARY

    if any(word in q for word in ["summary", "overview", "describe"]):

        return (
            f"### Dataset Summary\n\n"
            f"- Rows: {len(data):,}\n"
            f"- Columns: {len(data.columns)}\n"
            f"- Missing Values: {int(data.isnull().sum().sum()):,}\n"
            f"- Duplicates: {int(data.duplicated().sum()):,}"
        )

    return (
        "I couldn't understand that question yet.\n\n"
        "Try asking:\n"
        "- Total Sales\n"
        "- Average Sales\n"
        "- Highest Sales\n"
        "- Missing Values\n"
        "- Duplicate Rows\n"
        "- Sales by Region\n"
        "- Top 10 Quantity\n"
        "- Dataset Summary"
    )


# ==========================================
# CHATBOT INTERFACE
# ==========================================

with tab_chat:

    st.subheader("🤖 MY AI DATA ASSISTANT")

    st.caption(
        "Ask questions about your uploaded dataset in simple English."
    )

    st.info(
        "This is a local rule-based data assistant. "
        "It analyses your uploaded data without an external AI API."
    )

    st.markdown("### 💡 Try These Questions")

    suggestions = [
        "Total Sales",
        "Average Sales",
        "Highest Sales",
        "Missing Values",
        "Duplicate Rows",
        "Sales by Region",
        "Dataset Summary"
    ]

    cols = st.columns(4)

    for i, suggestion in enumerate(suggestions):

        with cols[i % 4]:

            if st.button(suggestion, key=f"suggestion_{i}"):

                response = answer_data_question(suggestion, df)

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": suggestion
                })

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

        response = answer_data_question(prompt, df)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    if st.button("🗑️ Clear Chat History"):

        st.session_state.chat_history = []

        st.rerun()


# ==========================================
# ABOUT & OWNERSHIP
# ==========================================

with tab_about:

    st.subheader("⚡ MY AI ANALYST")

    st.markdown("""
    **Your Intelligent Data Analysis Dashboard**

    Analyse datasets, generate insights, create charts,
    clean data and ask questions about your uploaded files.
    """)

    st.markdown("### Ownership & Credits")

    st.success("Created by Kailash Chandra")

    st.write(
        "**Technology:** Python • Streamlit • Pandas • NumPy • Plotly"
    )

    st.write("**Version:** 2.0")


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    "<center style='color:#00FFB3;'>"
    "⚡ MY AI ANALYST | Created by Kailash Chandra | V2.0"
    "</center>",
    unsafe_allow_html=True
)
