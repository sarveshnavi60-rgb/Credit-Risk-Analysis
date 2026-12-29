import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Credit Risk Analysis",
    page_icon="📊",
    layout="wide"
)

df = pd.read_csv("creditrisk_final.csv")


# Sidebar Navigation

st.sidebar.title("Credit Risk Analysis")

menu = st.sidebar.selectbox(
    "Navigation",
    [
        "Home",
        "Data Analysis",
        "Loan Charts",
        "Credit Risk Insights",
        "SQL Analysis"
    ]
)


# Home Page

if menu == "Home":

    st.title("Credit Risk Analysis Dashboard")

    st.write("Loan Application Data Analysis")

    st.subheader("Dataset Overview")

    col1, col2 = st.columns(2)

    col1.metric("Total Rows", df.shape[0])

    col2.metric("Total Columns", df.shape[1])

    st.write("Dataset Shape:", df.shape)

    st.subheader("Dataset Columns")

    st.write(df.columns.tolist())
elif menu == "Data Analysis":

# Dashboard Filters

 st.sidebar.subheader("Dashboard Filters")

# Loan Type Filter
loan_types = sorted(
    df['NAME_CONTRACT_TYPE'].dropna().unique().tolist()
)

selected_type = st.sidebar.selectbox(
    "Select Loan Type",
    ["All"] + loan_types
)

# Loan Status Filter
loan_status = sorted(
    df['NAME_CONTRACT_STATUS'].dropna().unique().tolist()
)

selected_status = st.sidebar.selectbox(
    "Select Loan Status",
    ["All"] + loan_status
)

# Apply Filters
filtered_df = df.copy()

if selected_type != "All":
    filtered_df = filtered_df[
        filtered_df['NAME_CONTRACT_TYPE'] == selected_type
    ]

if selected_status != "All":
    filtered_df = filtered_df[
        filtered_df['NAME_CONTRACT_STATUS'] == selected_status
    ]

st.write("Filtered Applications:", len(filtered_df))


# KPI Metrics

st.subheader("Financial KPI Dashboard")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Applications",
    f"{len(filtered_df):,}"
)

col2.metric(
    "Total Loan Amount",
    f"{filtered_df['AMT_CREDIT'].sum():,.2f}"
)

col3.metric(
    "Average Loan Amount",
    f"{filtered_df['AMT_CREDIT'].mean():,.2f}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Highest Loan Amount",
    f"{filtered_df['AMT_CREDIT'].max():,.2f}"
)

col5.metric(
    "Average Annuity",
    f"{filtered_df['AMT_ANNUITY'].mean():,.2f}"
)

col6.metric(
    "Missing Values",
    f"{filtered_df.isnull().sum().sum():,}"
)

st.subheader("Loan Application Dataset")

st.dataframe(filtered_df, width="stretch")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Applications",
    f"{len(df):,}"
)

col2.metric(
    "Total Loan Amount",
    f"{df['AMT_CREDIT'].sum():,.0f}"
)

col3.metric(
    "Average Loan Amount",
    f"{df['AMT_CREDIT'].mean():,.2f}"
)

col4.metric(
    "Total Missing Values",
    int(df.isnull().sum().sum())
)
st.subheader("Loan Contract Type Analysis")

contract_count = filtered_df['NAME_CONTRACT_TYPE'].value_counts()

fig = px.bar(
    x=contract_count.index,
    y=contract_count.values,
    labels={
        'x': 'Loan Type',
        'y': 'Number of Applications'
    },
    title="Loan Applications by Contract Type"
)

st.plotly_chart(fig, width="stretch")
st.subheader("Loan Amount Distribution")

fig = px.histogram(
    filtered_df,
    x="AMT_CREDIT",
    nbins=30,
    title="Distribution of Loan Amount"
)

st.plotly_chart(fig, width="stretch")

# Correlation Heatmap
st.subheader("Correlation Heatmap")

numeric_df = filtered_df.select_dtypes(include=['number'])

corr_matrix = numeric_df.corr()

fig = px.imshow(
    corr_matrix,
    aspect="auto",
    color_continuous_scale="RdBu_r",
    title="Correlation Between Numerical Features"
)

st.plotly_chart(fig, width="stretch")


# Loan Status Pie Chart
st.subheader("Loan Application Status")

status_count = filtered_df['NAME_CONTRACT_STATUS'].value_counts()

fig = px.pie(
    names=status_count.index,
    values=status_count.values,
    title="Loan Application Status",
    hole=0.4
)

st.plotly_chart(fig, width="stretch")


# Loan Amount by Contract Type

st.subheader("Loan Amount by Contract Type")

loan_amount = filtered_df.groupby(
    'NAME_CONTRACT_TYPE'
)['AMT_CREDIT'].sum().reset_index()

fig = px.bar(
    loan_amount,
    x='NAME_CONTRACT_TYPE',
    y='AMT_CREDIT',
    color='NAME_CONTRACT_TYPE',
    title='Total Loan Amount by Contract Type',
    labels={
        'NAME_CONTRACT_TYPE': 'Loan Type',
        'AMT_CREDIT': 'Total Loan Amount'
    }
)

st.plotly_chart(fig, width="stretch")


# Loan Amount vs Annuity

st.subheader("Loan Amount vs Annuity")

fig = px.scatter(
    filtered_df,
    x="AMT_CREDIT",
    y="AMT_ANNUITY",
    color="NAME_CONTRACT_TYPE",
    hover_data=["NAME_CONTRACT_STATUS"],
    title="Loan Amount vs Annuity Analysis"
)

st.plotly_chart(fig, width="stretch")


# Down Payment Analysis

st.subheader("Down Payment Analysis")

down_payment = filtered_df.groupby(
    "NAME_CONTRACT_TYPE"
)["AMT_DOWN_PAYMENT"].mean().reset_index()

fig = px.bar(
    down_payment,
    x="NAME_CONTRACT_TYPE",
    y="AMT_DOWN_PAYMENT",
    color="NAME_CONTRACT_TYPE",
    title="Average Down Payment by Loan Type",
    labels={
        "NAME_CONTRACT_TYPE": "Loan Type",
        "AMT_DOWN_PAYMENT": "Average Down Payment"
    }
)

st.plotly_chart(fig, width="stretch")


# Previous Application Outcome Analysis

st.subheader("Previous Application Outcome Analysis")

outcome = filtered_df.groupby(
    ["NAME_CONTRACT_TYPE", "NAME_CONTRACT_STATUS"]
).size().reset_index(name="Applications")

fig = px.bar(
    outcome,
    x="NAME_CONTRACT_TYPE",
    y="Applications",
    color="NAME_CONTRACT_STATUS",
    barmode="group",
    title="Application Outcomes by Loan Type",
    labels={
        "NAME_CONTRACT_TYPE": "Loan Type",
        "NAME_CONTRACT_STATUS": "Application Status",
        "Applications": "Number of Applications"
    }
)

st.plotly_chart(fig, width="stretch")


# Customer Segment Comparison Report

st.subheader("Customer Segment Comparison Report")

# Customer Type Distribution

customer_count = filtered_df["NAME_CLIENT_TYPE"].value_counts().reset_index()

customer_count.columns = ["Customer Type", "Count"]

fig = px.bar(
    customer_count,
    x="Customer Type",
    y="Count",
    color="Customer Type",
    title="Customer Type Distribution"
)

st.plotly_chart(fig, width="stretch")


# Average Loan Amount by Customer Type

avg_loan = filtered_df.groupby(
    "NAME_CLIENT_TYPE"
)["AMT_CREDIT"].mean().reset_index()

fig = px.bar(
    avg_loan,
    x="NAME_CLIENT_TYPE",
    y="AMT_CREDIT",
    color="NAME_CLIENT_TYPE",
    title="Average Loan Amount by Customer Type"
)

st.plotly_chart(fig, width="stretch")


# Application Status by Customer Type

segment_status = filtered_df.groupby(
    ["NAME_CLIENT_TYPE", "NAME_CONTRACT_STATUS"]
).size().reset_index(name="Applications")

fig = px.bar(
    segment_status,
    x="NAME_CLIENT_TYPE",
    y="Applications",
    color="NAME_CONTRACT_STATUS",
    barmode="group",
    title="Application Status by Customer Type"
)

st.plotly_chart(fig, width="stretch")
# MySQL Connection

def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Yogasekar95@",
        database="credit_risk"
    )

# Credit Risk Indicator Summary

st.subheader("Credit Risk Indicator Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Applications",
    f"{len(filtered_df):,}"
)

col2.metric(
    "Average Credit Amount",
    f"{filtered_df['AMT_CREDIT'].mean():,.2f}"
)

col3.metric(
    "Average Down Payment",
    f"{filtered_df['AMT_DOWN_PAYMENT'].mean():,.2f}"
)


# Refused Applications Analysis

st.subheader("Application Refusal Analysis")

total_apps = len(filtered_df)

refused_apps = (
    filtered_df["NAME_CONTRACT_STATUS"]
    .astype(str)
    .str.upper()
    .eq("REFUSED")
    .sum()
)

refusal_rate = (
    (refused_apps / total_apps) * 100
    if total_apps > 0 else 0
)

col1, col2 = st.columns(2)

col1.metric(
    "Refused Applications",
    f"{refused_apps:,}"
)

col2.metric(
    "Application Refusal Rate",
    f"{refusal_rate:.2f}%"
)


# Loan Amount vs Application Amount

fig = px.scatter(
    filtered_df,
    x="AMT_APPLICATION",
    y="AMT_CREDIT",
    color="NAME_CONTRACT_TYPE",
    title=" Loan Amount vs Application Amount"

)

st.plotly_chart(
    fig,
    width="stretch",
    key="loan_application_chart"
)



# Contract Status vs Rejection Reason Analysis

st.subheader("Contract Status vs Rejection Reason Distribution")

status_reason = filtered_df.groupby(
    ["NAME_CONTRACT_STATUS", "CODE_REJECT_REASON"]
).size().reset_index(name="Applications")

fig = px.bar(
    status_reason,
    x="NAME_CONTRACT_STATUS",
    y="Applications",
    color="CODE_REJECT_REASON",
    barmode="group",
    title="Contract Status vs Rejection Reason Distribution"
)

st.plotly_chart(
    fig,
    width="stretch",
    key="status_rejection_chart"
)

# Customer Profile & Financial Summary

st.subheader("Customer Profile & Financial Summary")

col1, col2 = st.columns(2)

col1.metric(
    "Customer Type Categories",
        filtered_df["NAME_CLIENT_TYPE"].nunique()
    )

col2.metric(
        "Average Loan Amount",
        f"{filtered_df['AMT_CREDIT'].mean():,.2f}"
    )

# Customer Type Distribution

customer_data = filtered_df["NAME_CLIENT_TYPE"].value_counts().reset_index()
customer_data.columns = ["Customer Type", "Applications"]

fig = px.bar(
    customer_data,
    x="Customer Type",
    y="Applications",
    title="Customer Type Distribution"
)

st.plotly_chart(
    fig,
    width="stretch",
    key="customer_profile_chart"
)

# SQL Analysis

if menu == "SQL Analysis":
    st.success("SQL Analysis Page Opened!")

    st.subheader("SQL Analysis")
queries = {
        "1. Total Applications":
            "SELECT COUNT(*) AS total_applications FROM credit_risk_cleaned",

        "2. Loan Contract Type":
            "SELECT NAME_CONTRACT_TYPE, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_CONTRACT_TYPE",

        "3. Loan Application Status":
            "SELECT NAME_CONTRACT_STATUS, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_CONTRACT_STATUS",

        "4. Total Loan Amount":
            "SELECT SUM(AMT_CREDIT) AS total_loan_amount FROM credit_risk_cleaned",

        "5. Average Loan Amount":
            "SELECT AVG(AMT_CREDIT) AS average_loan_amount FROM credit_risk_cleaned",

        "6. Highest Loan Amount":
            "SELECT MAX(AMT_CREDIT) AS highest_loan FROM credit_risk_cleaned",

        "7. Lowest Loan Amount":
            "SELECT MIN(AMT_CREDIT) AS lowest_loan FROM credit_risk_cleaned",

        "8. Average Annuity":
            "SELECT AVG(AMT_ANNUITY) AS average_annuity FROM credit_risk_cleaned",

        "9. Loan Amount by Contract Type":
         "SELECT NAME_CONTRACT_TYPE, SUM(AMT_CREDIT) AS total_credit FROM credit_risk_cleaned GROUP BY NAME_CONTRACT_TYPE",

        "10. Average Down Payment":
            "SELECT NAME_CONTRACT_TYPE, AVG(AMT_DOWN_PAYMENT) AS average_down_payment FROM credit_risk_cleaned GROUP BY NAME_CONTRACT_TYPE",
   
        "11. Payment Type Analysis":
             "SELECT NAME_PAYMENT_TYPE, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_PAYMENT_TYPE",

        "12. Client Type Analysis":
             "SELECT NAME_CLIENT_TYPE, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_CLIENT_TYPE",

        "13. Portfolio Analysis":
             "SELECT NAME_PORTFOLIO, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_PORTFOLIO",

        "14. Product Type Analysis":
             "SELECT NAME_PRODUCT_TYPE, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_PRODUCT_TYPE",

        "15. Channel Type Analysis":
             "SELECT CHANNEL_TYPE, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY CHANNEL_TYPE",

        "16. Weekday Analysis":
             "SELECT WEEKDAY_APPR_PROCESS_START, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY WEEKDAY_APPR_PROCESS_START",

        "17. Loan Purpose Analysis":
             "SELECT NAME_CASH_LOAN_PURPOSE, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_CASH_LOAN_PURPOSE",

        "18. Rejection Reason Analysis":
             "SELECT CODE_REJECT_REASON, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY CODE_REJECT_REASON",

        "19. Seller Industry Analysis":
             "SELECT NAME_SELLER_INDUSTRY, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NAME_SELLER_INDUSTRY",

        "20. Insured Applications":
             "SELECT NFLAG_INSURED_ON_APPROVAL, COUNT(*) AS total FROM credit_risk_cleaned GROUP BY NFLAG_INSURED_ON_APPROVAL"
}    
    


selected_query = st.selectbox(
        "Select SQL Query",
        list(queries.keys())
    )

st.code(queries[selected_query], language="sql")

if st.button("Run SQL Query"):

        conn = None
        cursor = None

        try:
            conn = create_connection()
            cursor = conn.cursor()

            cursor.execute(queries[selected_query])

            result = cursor.fetchall()

            columns = [col[0] for col in cursor.description]

            result_df = pd.DataFrame(result, columns=columns)

            st.success("SQL Query Executed Successfully!")

            st.dataframe(result_df, width="stretch")

        except mysql.connector.Error as e:
            st.error(f"MySQL Error: {e}")

        finally:
            if cursor is not None:
                cursor.close()

            if conn is not None and conn.is_connected():
                conn.close()


# Credit Risk Insights

st.subheader("📊 Credit Risk Insights")

st.subheader("Important Findings")

contract_counts = filtered_df["NAME_CONTRACT_TYPE"].value_counts()

if not contract_counts.empty:
    most_common_loan = contract_counts.idxmax()
else:
    most_common_loan = "No Data"

average_loan = filtered_df["AMT_CREDIT"].mean()
highest_loan = filtered_df["AMT_CREDIT"].max()
total_applications = len(filtered_df)

st.write(f"1. Most common loan type: {most_common_loan}")
st.write(f"2. Average loan amount: {average_loan:,.2f}")
st.write(f"3. Highest loan amount: {highest_loan:,.2f}")
st.write(f"4. Total loan applications: {total_applications:,}")

# Download Filtered Data

st.subheader("Download Loan Data")

csv = filtered_df.to_csv(index=False).encode('utf-8')

st.download_button(
    label="Download CSV",
    data=csv,
    file_name="filtered_credit_risk_data.csv",
    mime="text/csv"
)    