import os

import streamlit as st
import pandas as pd
import plotly.express as px

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = [
    "#3B82F6", "#22C55E", "#F59E0B",
    "#EF4444", "#A78BFA", "#06B6D4"
]
px.defaults.color_continuous_scale = [
    "#60A5FA", "#2563EB"
]
import requests

API_BASE_URL = os.getenv("SUPPORTIQ_API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="SupportIQ",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>

[data-testid="stMetric"] {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 20px;
}

[data-testid="stMetricValue"] {
    color: #60A5FA;
    font-weight: 700;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #334155;
}

[data-testid="stSidebar"] h1 {
    color: #60A5FA;
    font-weight: 800;
}

[data-testid="stForm"] {
    background-color: #162033;
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 24px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

.stButton button,
.stFormSubmitButton button {
    border-radius: 8px;
    font-weight: 600;
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

h1, h2, h3 {
    letter-spacing: -0.4px;
}

</style>
""", unsafe_allow_html=True)

st.sidebar.title("SupportIQ")
st.sidebar.caption("AI-Powered Customer Support & Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview Dashboard",
        "Create Support Ticket",
        "Ticket Management",
        "Human Review Centre",
        "Model Performance"
    ]
)

try:
    response = requests.get(
        f"{API_BASE_URL}/health",
        timeout=5
    )
    response.raise_for_status()
    st.sidebar.success("Backend Connected")
except requests.RequestException:
    st.sidebar.error("Backend Disconnected")

st.title(page)

st.sidebar.divider()
st.sidebar.caption("Developed by Prince Yadav")


if page == "Overview Dashboard":

    st.caption("Real-time support ticket monitoring and operational intelligence")
    st.info("Development environment — demo ticket data")

    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics",
            timeout=10
        )
        response.raise_for_status()
        analytics = response.json()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Tickets",
            analytics["total_tickets"]
        )

        col2.metric(
            "Pending Approval",
            analytics["pending_tickets"]
        )

        col3.metric(
            "Reviewed Tickets",
            analytics["reviewed_tickets"]
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Approval Rate",
            f'{analytics["approval_rate"]:.2f}%'
        )

        col5.metric(
            "Review Completion",
            f'{analytics["review_completion_rate"]:.2f}%'
        )

        col6.metric(
            "Safety Override Rate",
            f'{analytics["safety_override_rate"]:.2f}%'
        )

        st.caption('Safety override rate measures how often response safeguards intervene. A higher rate does not necessarily indicate better model performance.')
        st.divider()


        def distribution_df(values, label):
            return pd.DataFrame(
                list(values.items()),
                columns=[label, "Tickets"]
            )

        col1, col2 = st.columns(2)

        category_df = distribution_df(
            analytics["category_distribution"],
            "Category"
        )

        fig_category = px.bar(
            category_df,
            x="Tickets",
            y="Category",
            orientation="h",
            title="Ticket Category Distribution",
            color="Tickets",
            color_continuous_scale="Blues"
        )

        col1.plotly_chart(fig_category, width="stretch")

        approval_df = distribution_df({
            "Approved": analytics["approved_tickets"],
            "Edited & Approved": analytics["edited_and_approved_tickets"],
            "Rejected": analytics["rejected_tickets"],
            "Pending": analytics["pending_tickets"]
        }, "Status")

        fig_approval = px.pie(
            approval_df,
            names="Status",
            values="Tickets",
            hole=0.55,
            title="Response Approval Status",
            color="Status",
            color_discrete_map={
                "Approved": "#22C55E",
                "Edited & Approved": "#3B82F6",
                "Rejected": "#EF4444",
                "Pending": "#F59E0B"
            }
        )

        col2.plotly_chart(fig_approval, width="stretch")

        col3, col4 = st.columns(2)

        retrieval_df = distribution_df(
            analytics["retrieval_distribution"],
            "Retrieval Status"
        )

        fig_retrieval = px.pie(
            retrieval_df,
            names="Retrieval Status",
            values="Tickets",
            hole=0.55,
            title="RAG Knowledge Retrieval"
        )

        col3.plotly_chart(fig_retrieval, width="stretch")

        model_df_chart = distribution_df(
            analytics["classification_model_distribution"],
            "Model"
        )

        fig_model = px.bar(
            model_df_chart,
            x="Model",
            y="Tickets",
            color="Model",
            title="Classification Model Usage"
        )

        col4.plotly_chart(fig_model, width="stretch")

        st.divider()


        st.subheader("Recent Support Tickets")

        ticket_response = requests.get(
            f"{API_BASE_URL}/tickets",
            timeout=10
        )
        ticket_response.raise_for_status()

        recent_df = pd.DataFrame(
            ticket_response.json()["tickets"]
        )

        if not recent_df.empty:

            recent_df["effective_category"] = (
                recent_df["reviewed_category"]
                .fillna(recent_df["predicted_category"])
            )

            recent_df["confidence_score"] = (
                recent_df["confidence_score"] * 100
            ).round(2)

            recent_df = recent_df.sort_values(
                "ticket_id", ascending=False
            ).head(10)

            recent_df = recent_df[[
                "ticket_id",
                "issue_description",
                "effective_category",
                "confidence_score",
                "approval_status"
            ]].rename(columns={
                "ticket_id": "Ticket ID",
                "issue_description": "Customer Issue",
                "effective_category": "Category",
                "confidence_score": "AI Confidence (%)",
                "approval_status": "Approval Status"
            })

            st.dataframe(
                recent_df,
                width="stretch",
                hide_index=True
            )

        else:
            st.info("No support tickets available.")

    except requests.RequestException:
        st.error("Unable to retrieve dashboard analytics.")


if page == "Create Support Ticket":

    st.caption("AI-powered ticket classification and response generation")
    st.info("Use fictional customer information for demonstration.")

    with st.form("create_ticket_form"):

        issue = st.text_area(
            "Customer Issue",
            placeholder="Describe the customer problem...",
            max_chars=2000,
            height=150
        )

        col1, col2 = st.columns(2)

        product = col1.text_input("Product", "Payment Gateway")

        channel = col2.selectbox(
            "Support Channel",
            ["Email", "Chat", "Phone", "Web", "Social Media"]
        )

        region = col1.selectbox(
            "Region",
            ["Asia", "Europe", "North America", "Other"]
        )

        language = col2.selectbox(
            "Language",
            ["English", "Hindi", "German", "French", "Spanish", "Other"]
        )

        subscription = col1.selectbox(
            "Subscription Type",
            ["Free", "Basic", "Premium", "Enterprise"]
        )

        tenure = col2.number_input(
            "Customer Tenure (Months)",
            min_value=0,
            value=12
        )

        previous_tickets = st.number_input(
            "Previous Support Tickets",
            min_value=0,
            value=0
        )

        submitted = st.form_submit_button(
            "Create Support Ticket",
            type="primary",
            width="stretch"
        )

    if submitted:

        if len(issue.strip()) < 3:
            st.error("Please enter a valid customer issue.")

        else:

            payload = {
                "issue_description": issue.strip(),
                "product": product,
                "channel": channel,
                "region": region,
                "language": language,
                "subscription_type": subscription,
                "customer_tenure_months": int(tenure),
                "previous_tickets": int(previous_tickets)
            }

            try:

                with st.spinner("SupportIQ is processing the ticket..."):

                    response = requests.post(
                        f"{API_BASE_URL}/tickets",
                        json=payload,
                        timeout=180
                    )

                    response.raise_for_status()
                    result = response.json()

                st.success(
                    f'Ticket #{result["ticket_id"]} created successfully.'
                )

                st.subheader("AI Classification")

                c1, c2 = st.columns(2)

                c1.metric(
                    "Predicted Category",
                    result["predicted_category"]
                )

                c2.metric(
                    "Model Confidence",
                    f'{result["confidence_score"] * 100:.2f}%'
                )

                if result["classification_status"] == "MANUAL_REVIEW_REQUIRED":
                    st.warning("Manual category review required.")

                st.subheader("Alternative Categories")

                st.dataframe(
                    pd.DataFrame(result["alternative_categories"]),
                    width="stretch",
                    hide_index=True
                )

                st.subheader("AI-Generated Response")

                st.write(result["ai_response"])

                st.write(
                    "Retrieval Status:",
                    result["retrieval_status"]
                )

                st.warning("Response requires human approval before use.")

            except requests.RequestException:
                st.error(
                    "Ticket creation could not be confirmed. "
                    "Check Ticket Management before retrying."
                )


if page == "Ticket Management":

    st.caption("Search, filter and inspect support tickets")

    try:
        response = requests.get(
            f"{API_BASE_URL}/tickets",
            timeout=10
        )
        response.raise_for_status()

        data = pd.DataFrame(response.json()["tickets"])

        if data.empty:
            st.info("No support tickets available.")

        else:

            data["effective_category"] = (
                data["reviewed_category"]
                .fillna(data["predicted_category"])
            )

            search = st.text_input(
                "Search Tickets",
                placeholder="Search customer issues or ticket IDs..."
            )

            col1, col2 = st.columns(2)

            selected_status = col1.selectbox(
                "Approval Status",
                ["All"] + sorted(
                    data["approval_status"].dropna().unique().tolist()
                )
            )

            selected_category = col2.selectbox(
                "Category",
                ["All"] + sorted(
                    data["effective_category"].dropna().unique().tolist()
                )
            )

            filtered = data.copy()

            if search.strip():
                filtered = filtered[
                    filtered["issue_description"].str.contains(
                        search.strip(), case=False, regex=False, na=False
                    )
                    |
                    filtered["ticket_id"].astype(str).str.contains(
                        search.strip(), regex=False
                    )
                ]

            if selected_status != "All":
                filtered = filtered[
                    filtered["approval_status"] == selected_status
                ]

            if selected_category != "All":
                filtered = filtered[
                    filtered["effective_category"] == selected_category
                ]

            st.metric("Matching Tickets", len(filtered))

            st.dataframe(
                filtered[[
                    "ticket_id",
                    "issue_description",
                    "effective_category",
                    "approval_status",
                    "retrieval_status"
                ]].rename(columns={
                    "ticket_id": "Ticket ID",
                    "issue_description": "Customer Issue",
                    "effective_category": "Category",
                    "approval_status": "Approval Status",
                    "retrieval_status": "Knowledge Retrieval"
                }),
                width="stretch",
                hide_index=True
            )

            if not filtered.empty:

                selected_ticket = st.selectbox(
                    "Inspect Ticket",
                    filtered["ticket_id"].tolist()
                )

                ticket_response = requests.get(
                    f"{API_BASE_URL}/tickets/{selected_ticket}",
                    timeout=10
                )
                ticket_response.raise_for_status()

                ticket = ticket_response.json()

                st.subheader(f"Ticket #{selected_ticket}")

                st.write("Customer Issue:", ticket["issue_description"])
                st.write("AI Prediction:", ticket["predicted_category"])
                st.write("Human-reviewed Category:",
                         ticket["reviewed_category"] or "Not reviewed")

                st.write("Classification Model:",
                         ticket["classification_model"] or "Legacy Baseline")

                st.write("AI Confidence:",
                         f'{ticket["confidence_score"] * 100:.2f}%')

                st.write("Approval Status:", ticket["approval_status"])

                st.subheader("AI Response")
                st.write(ticket["ai_response"])

                if ticket["approved_response"]:
                    st.subheader("Human-approved Response")
                    st.write(ticket["approved_response"])

                with st.expander("Complete Ticket Details"):
                    st.json(ticket)

    except requests.RequestException:
        st.error("Unable to retrieve support tickets.")


if page == "Human Review Centre":

    st.caption("Human-in-the-loop validation and AI governance")

    try:
        response = requests.get(
            f"{API_BASE_URL}/tickets",
            timeout=10
        )
        response.raise_for_status()

        tickets = response.json()["tickets"]

        if "review_message" in st.session_state:
            st.success(st.session_state.pop("review_message"))

        pending = [
            ticket for ticket in tickets
            if ticket["approval_status"] == "PENDING_APPROVAL"
        ]

        category_pending = [
            ticket for ticket in tickets
            if ticket["reviewed_category"] is None
        ]

        col1, col2 = st.columns(2)

        col1.metric("Pending Response Reviews", len(pending))
        col2.metric("Pending Category Reviews", len(category_pending))

        response_tab, category_tab = st.tabs([
            "Response Approval",
            "Category Review"
        ])

        with response_tab:

            if not pending:
                st.success("No pending response reviews.")

            else:

                ticket_id = st.selectbox(
                    "Select Pending Ticket",
                    [ticket["ticket_id"] for ticket in pending],
                    key="response_ticket"
                )

                ticket = next(
                    t for t in pending
                    if t["ticket_id"] == ticket_id
                )

                st.write("Customer Issue:", ticket["issue_description"])
                st.write("Original AI Category:", ticket["predicted_category"])

                if ticket["reviewed_category"]:
                    st.success(
                        f'Human-reviewed Category: {ticket["reviewed_category"]}'
                    )
                else:
                    st.info("Category review pending.")

                st.subheader("AI-Generated Response")
                st.write(ticket["ai_response"])

                if ticket["safety_flag"]:
                    st.warning("Safety flag detected. Edit or reject this response.")

                actions = ["Edit and Approve", "Reject"]

                if not ticket["safety_flag"]:
                    actions.insert(0, "Approve")

                action = st.radio(
                    "Review Decision",
                    actions,
                    key=f"action_{ticket_id}"
                )

                edited_response = None

                if action == "Edit and Approve":
                    edited_response = st.text_area(
                        "Edited Response",
                        value=ticket["ai_response"],
                        max_chars=5000,
                        key=f"edit_{ticket_id}"
                    )

                if st.button("Submit Response Review", type="primary"):

                    action_map = {
                        "Approve": "approve",
                        "Edit and Approve": "edit",
                        "Reject": "reject"
                    }

                    result = requests.post(
                        f"{API_BASE_URL}/tickets/{ticket_id}/review",
                        json={
                            "action": action_map[action],
                            "edited_response": edited_response
                        },
                        timeout=15
                    )

                    if result.status_code == 200:
                        st.session_state["review_message"] = (
                            f"Ticket #{ticket_id} reviewed successfully."
                        )
                        st.rerun()
                    else:
                        st.error(result.json().get("detail", "Review failed."))

        with category_tab:

            if not category_pending:
                st.success("No pending category reviews.")

            else:

                category_ticket_id = st.selectbox(
                    "Select Ticket for Category Review",
                    [t["ticket_id"] for t in category_pending],
                    key="category_ticket"
                )

                ticket = next(
                    t for t in category_pending
                    if t["ticket_id"] == category_ticket_id
                )

                st.write("Customer Issue:", ticket["issue_description"])
                st.write("Original AI Prediction:", ticket["predicted_category"])
                st.write("AI Confidence:", f'{ticket["confidence_score"] * 100:.2f}%')

                if ticket["alternative_categories"]:
                    import json
                    st.dataframe(
                        pd.DataFrame(
                            json.loads(ticket["alternative_categories"])
                        ),
                        width="stretch",
                        hide_index=True
                    )

                categories = [
                    "Account Management",
                    "Authentication & Access",
                    "Billing",
                    "Bugs & Errors",
                    "Data Sync",
                    "Integrations & API",
                    "Onboarding & How-To",
                    "Performance",
                    "Refunds",
                    "Security",
                    "Subscription"
                ]

                reviewed_category = st.selectbox(
                    "Confirm or Correct Category",
                    categories,
                    index=categories.index(ticket["predicted_category"]),
                    key=f"category_{category_ticket_id}"
                )

                if st.button("Submit Category Review", type="primary"):

                    result = requests.post(
                        f"{API_BASE_URL}/tickets/{category_ticket_id}/category-review",
                        json={"reviewed_category": reviewed_category},
                        timeout=15
                    )

                    if result.status_code == 200:
                        st.session_state["review_message"] = (
                            f"Category review completed for ticket #{category_ticket_id}."
                        )
                        st.rerun()
                    else:
                        st.error(result.json().get("detail", "Category review failed."))

    except requests.RequestException:
        st.error("Unable to complete the review operation. Refresh before retrying.")


if page == "Model Performance":

    st.caption("Machine learning evaluation and model governance")

    st.subheader("Model Comparison")

    comparison = pd.DataFrame({
        "Model": [
            "TF-IDF + SGDClassifier",
            "Sentence Transformer + Logistic Regression"
        ],
        "Correct Predictions": [7, 12],
        "Total Queries": [12, 12]
    })

    comparison["Accuracy (%)"] = (
        comparison["Correct Predictions"]
        / comparison["Total Queries"] * 100
    ).round(2)

    col1, col2, col3 = st.columns(3)

    col1.metric("Baseline Accuracy", "58.33%")
    col2.metric("Semantic Accuracy", "100.00%")
    col3.metric("Improvement", "+41.67 pp")

    st.caption("Evaluation on 12 AI-assisted development queries.")

    fig = px.bar(
        comparison,
        x="Model",
        y="Accuracy (%)",
        color="Model",
        text="Accuracy (%)",
        title="Baseline vs Semantic Classifier",
        range_y=[0, 110]
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()

    st.subheader("Fresh Query Validation")

    c1, c2, c3 = st.columns(3)

    c1.metric("Validation Queries", 33)
    c2.metric("Correct Predictions", 32)
    c3.metric("Accuracy", "96.97%")

    routing = pd.DataFrame({
        "Routing Status": [
            "Category Suggested",
            "Manual Review Required"
        ],
        "Queries": [28, 5]
    })

    fig_routing = px.pie(
        routing,
        names="Routing Status",
        values="Queries",
        hole=0.55,
        title="Confidence-Based Classification Routing"
    )

    st.plotly_chart(fig_routing, width="stretch")

    st.caption("Experimental classification threshold: 70%")

    st.divider()

    st.subheader("Operational Model Monitoring")

    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics",
            timeout=10
        )

        response.raise_for_status()
        metrics = response.json()

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Human-reviewed Categories",
            metrics["human_reviewed_categories"]
        )

        c2.metric(
            "Corrected Categories",
            metrics["corrected_categories"]
        )

        c3.metric(
            "Total Demo Tickets",
            metrics["total_tickets"]
        )

        st.dataframe(
            pd.DataFrame(
                list(metrics["classification_model_distribution"].items()),
                columns=["Classification Model", "Tickets"]
            ),
            width="stretch",
            hide_index=True
        )

    except requests.RequestException:
        st.error("Unable to retrieve model monitoring data.")

    st.warning(
        "Evaluation uses templated datasets and AI-assisted validation "
        "queries. Results do not establish production-level accuracy. "
        "Human review remains mandatory."
    )
