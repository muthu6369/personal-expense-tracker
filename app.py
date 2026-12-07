
import streamlit as st
import pandas as pd
import os
from datetime import date

FILE = "expenses.csv"

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Smart Personal Expense Tracker")
st.write("Track, manage and analyze your daily expenses.")

# Create CSV if not available
if not os.path.exists(FILE):
    pd.DataFrame(columns=[
        "Date", "Category", "Description", "Amount"
    ]).to_csv(FILE, index=False)

# Load existing data
df = pd.read_csv(FILE)

# Add Expense
st.header("➕ Add New Expense")

with st.form("expense_form"):
    expense_date = st.date_input("Expense Date", date.today())

    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Shopping",
         "Education", "Bills", "Others"]
    )

    description = st.text_input("Description")

    amount = st.number_input(
        "Amount (₹)", min_value=1.0, step=10.0
    )

    submit = st.form_submit_button("Add Expense")

    if submit:
        new_expense = pd.DataFrame([{
            "Date": str(expense_date),
            "Category": category,
            "Description": description,
            "Amount": amount
        }])

        new_expense.to_csv(
            FILE, mode="a", header=False, index=False
        )

        st.success("Expense added successfully!")
        st.rerun()

# Reload data
df = pd.read_csv(FILE)
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)

st.divider()

# Monthly Filter
st.header("📊 Expense Dashboard")

filtered = df.copy()
if not df.empty:
    months = sorted(
        df["Date"].dropna().dt.strftime("%Y-%m").unique(),
        reverse=True
    )

    options = ["All Months"] + months

    selected_month = st.selectbox(
        "Select Month", options
    )

    if selected_month == "All Months":
        filtered = df.copy()
    else:
        filtered = df[
            df["Date"].dt.strftime("%Y-%m") == selected_month
        ].copy()

    # Budget
    st.subheader("💵 Monthly Budget")

    budget = st.number_input(
        "Set Your Budget (₹)",
        min_value=1.0,
        value=5000.0,
        step=500.0
    )

    total = filtered["Amount"].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Expenses", f"₹{total:.2f}")
    col2.metric("Transactions", len(filtered))
    col3.metric("Remaining Budget", f"₹{budget-total:.2f}")

    if total > budget:
        st.error("⚠️ Budget Exceeded! Reduce your expenses.")
    else:
        st.success("✅ You are within your budget!")

    st.progress(min(total / budget, 1.0))

    # Expense History
    st.subheader("📋 Expense History")

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )


# Edit and Delete Expenses
st.subheader("✏️ Manage Expenses")

if not filtered.empty:

    selected_id = st.selectbox(
        "Select an expense",
        filtered.index,
        format_func=lambda i: (
            f"{filtered.loc[i, 'Date'].date()} | "
            f"{filtered.loc[i, 'Category']} | "
            f"{filtered.loc[i, 'Description']} | "
            f"₹{filtered.loc[i, 'Amount']}"
        )
    )

    selected = df.loc[selected_id]

    with st.form("edit_expense"):
        st.write("Edit Selected Expense")

        new_date = st.date_input(
            "Date",
            value=selected["Date"].date()
        )

        categories = [
            "Food", "Travel", "Shopping",
            "Education", "Bills", "Others"
        ]

        new_category = st.selectbox(
            "Category",
            categories,
            index=categories.index(selected["Category"])
        )

        new_description = st.text_input(
            "Description",
            value=str(selected["Description"])
        )

        new_amount = st.number_input(
            "Amount",
            min_value=1.0,
            value=float(selected["Amount"])
        )

        update = st.form_submit_button("Update Expense")

        if update:
            df.loc[selected_id, "Date"] = pd.Timestamp(new_date)
            df.loc[selected_id, "Category"] = new_category
            df.loc[selected_id, "Description"] = new_description
            df.loc[selected_id, "Amount"] = new_amount

            df.to_csv(FILE, index=False)

            st.success("Expense updated successfully!")
            st.rerun()

    if st.button("🗑️ Delete Selected Expense"):
        df = df.drop(index=selected_id)
        df.to_csv(FILE, index=False)

        st.success("Expense deleted successfully!")
        st.rerun()

else:
    st.info("No expenses available to edit or delete.")


# Category Analysis
st.subheader("📈 Category-wise Expenses")

if not filtered.empty:
    category_total = filtered.groupby(
        "Category"
    )["Amount"].sum()

    st.bar_chart(category_total)


# Download Report
st.subheader("📥 Download Report")

report = filtered.copy()
report["Date"] = report["Date"].dt.strftime("%Y-%m-%d")

st.download_button(
    label="Download Expense Report",
    data=report.to_csv(index=False).encode("utf-8"),
    file_name="expense_report.csv",
    mime="text/csv"
)
