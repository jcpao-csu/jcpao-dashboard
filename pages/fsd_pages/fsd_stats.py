import streamlit as st
import pandas as pd

from read_data import query_table

# --- Import FSD data ---

ADMIN = query_table("SELECT * FROM fsd_admin")
ADMIN_EST = query_table("SELECT * FROM fsd_admin_est")
ADMIN_ENF = query_table("SELECT * FROM fsd_admin_enf")
JUDICIAL_PAT = query_table("SELECT * FROM fsd_judicial_pat")
JUDICIAL_ENF = query_table("SELECT * FROM fsd_judicial_enf")
# STAFF_TOTALS = query_table("SELECT * FROM fsd_staff_totals")

# --- Initialize requisite objects ---
today = pd.Timestamp.now()
today_date = today.date()
current_year = today.year

# year_range = pd.period_range(start="2014", end=today_date, freq="Y")
# month_range = pd.period_range(start="2014", end=today_date, freq="M")
# quarter_range = pd.period_range(start="2014", end=today_date, freq="Q")
# week_range = pd.period_range(start="2014", end=today_date, freq="W") # Mon - Sun (like Shoot Review)

# --- Initialize st.session_state ---

if "fsd_admin" not in st.session_state:
    st.session_state["fsd_admin"] = ADMIN

if "fsd_admin_est" not in st.session_state:
    st.session_state["fsd_admin_est"] = ADMIN_EST

if "fsd_admin_enf" not in st.session_state:
    st.session_state["fsd_admin_enf"] = ADMIN_ENF

if "fsd_judicial_pat" not in st.session_state:
    st.session_state["fsd_judicial_pat"] = JUDICIAL_PAT

if "fsd_judicial_enf" not in st.session_state:
    st.session_state["fsd_judicial_enf"] = JUDICIAL_ENF

# if "fsd_view" not in st.session_state:
#     st.session_state["fsd_view"] = "M"

# if "period_range" not in st.session_state:
#     st.session_state["period_range"] = pd.period_range(start="2014", end=today_date, freq="M")

# if "period_min" not in st.session_state:
#     st.session_state["period_min"] = 0

# if "period_max" not in st.session_state:
#     st.session_state["period_max"] = len(st.session_state["period_range"]) - 1

# dfs = ["fsd_admin", "fsd_admin_est", "fsd_admin_enf", "fsd_judicial_pat", "fsd_judicial_enf"]

# for df in dfs:
#     st.write(df)
#     st.write(st.session_state[df].columns)

# --- Streamlit page title ---

st.markdown("<h1 style='text-align: center;'>Family Support Division</h1>", unsafe_allow_html=True)
st.divider()

# --- Callback functions --- 
def get_period():
    """Changes period range on st.select_slider based on st.selectbox selection"""

    # Reset tables 
    st.session_state["fsd_admin"] = ADMIN.copy()
    st.session_state["fsd_admin_est"] = ADMIN_EST.copy()
    st.session_state["fsd_admin_enf"] = ADMIN_ENF.copy()
    st.session_state["fsd_judicial_pat"] = JUDICIAL_PAT.copy()
    st.session_state["fsd_judicial_enf"] = JUDICIAL_ENF.copy()

    # Establish period_range
    period_range = pd.period_range(start="2014", end=today_date, freq=st.session_state["fsd_view"])
    st.session_state["period_range"] = period_range
    # st.session_state["period_labels"] = period_range.astype(str) # Convert pd.PeriodIndex to str
    # st.session_state["range_min"] = 0
    # st.session_state["range_max"] = len(period_range) - 1

    # Groupby DFs
    dfs = ["fsd_admin", "fsd_admin_est", "fsd_admin_enf", "fsd_judicial_pat", "fsd_judicial_enf"]

    for df_key in dfs:
        if "MonthYr" not in st.session_state[df_key].columns:
            st.error(f"'{df_key}' is missing 'MonthYr'. Available columns: {st.session_state[df_key].columns.tolist()}")
        else:
            st.write(f"'{df_key}' has MonthYr OK")

    # Agg rules dict 
    df_agg = {
        "fsd_admin": {
            "New Cases Received/Opened": "sum" # int 
        },
        "fsd_admin_est": {
            "BOWs Established (# Of Children)": "sum", # int
            "Notice and Findings (Goal 100)": "sum", # int
            "Genetic Testing Results (Goal 100)": "sum", # int
            "Administrative Orders": "sum" # int
        },
        "fsd_admin_enf": {
            "Income Withholding Orders": "sum", # int
            "Collection": "sum", # $$
            "Percentage of Cases Paying": "mean" # % 
        },
        "fsd_judicial_pat": {
            "New Referrals": "sum", # int
            "BOWs Established (# Of Children)": "sum", # int
            "Judicial Orders (095-34 Only)": "sum" # int
        },
        "fsd_judicial_enf": {
            "New Referrals": "sum", # int
            "Collection": "sum", # $$
            "Civil Contempts Filed": "sum", # int
            "Misdemeanors Filed": "sum", # int
            "Misdemeanor Convictions": "sum", # int
            "Felonies Filed": "sum", # int
            "Felony Convictions": "sum", # int
            "Percentage of Cases Paying": "mean" # %
        }
    }

    for df in dfs:

        # Assign st.session_state to df
        groupby_df = st.session_state[df].copy()
        groupby_df["MonthYr"] = pd.to_datetime(groupby_df["MonthYr"], format="%Y-%m-%d", errors="coerce")
        groupby_df["MonthYr"] = groupby_df["MonthYr"].dt.to_period(st.session_state["fsd_view"])

        # Groupby df 
        groupby_df = (
            groupby_df.groupby(groupby_df["MonthYr"])
            .agg(df_agg[df])
            # .set_index("MonthYr")
            # .reindex(period_range.asfreq(st.session_state["fsd_view"]), fill_value=0)
            # .rename_axis("MonthYr")
            .reset_index()
        )

        # Re-assign groupby df to st.session_state
        st.session_state[df] = groupby_df

# def filter_data():
#     """Filters FSD data based on range selected via the st.select_slider"""

# --- st.sidebar input widgets & functions ---
def initiate_widgets(disabled: bool = False, color: str = "violet"):
    """
    Creates input widgets that help end user explore and interact with the data.
    """

    st.markdown(":green-background[:green[Filter data by:]]")

    # Filter by desired (time-level) view
    time_dict = {
        "M": "by Month",
        "Q": "by Quarter",
        "Y": "by Year"
    }

    # Time Interval (st.selectbox) that changes period_range (pd.PeriodIndex), range_min, and range_max
    filter_view = st.selectbox(
        label=f":{color}-background[:{color}[**Time Interval**] ⏰]", # time period / granularity 
        options=time_dict.keys(),
        index=0,
        format_func=lambda x: time_dict[x],
        key="fsd_view", # st.session_state["fsd_view"]
        help="Select the desired time interval through which you would like to examine the data.",
        on_change=get_period,
        placeholder="Select time interval to filter",
        disabled=disabled,
        label_visibility="visible",
        accept_new_options=False,
        width="stretch"
    )

    # Study period (Start & End)
    def fmt(p: pd.Period):
        view = st.session_state["fsd_view"]  # 'M', 'Q', or 'Y'
        if view == "M":
            return p.strftime("%b %Y")  # e.g., "Jan 2023"
        elif view == "Q":
            return f"Q{p.quarter} {p.year}"  # e.g., "Q2 2024"
        elif view == "Y":
            return str(p.year)  # e.g., "2023"
        else:
            return str(p)

    # Period Range (st.select_slider) that filters the data
    selected_index = st.select_slider( # Slider uses integer indices
        label=f":{color}-background[:{color}[**Time Range**] 🗓️]", # "Period Range"
        options=st.session_state["period_range"],
        value=(st.session_state["period_range"][0], st.session_state["period_range"][-1]),
        format_func=lambda p: fmt(p),
        key="period_view", # st.session_state["period_range"]
        help="Select the time period of which you would like to examine the data.",
        # on_change=,
        disabled=disabled,
        label_visibility="visible",
        width="stretch"
    )

    # # Return the period objects from filter
    # selected_periods = st.session_state["period_range"][selected_index[0] : selected_index[1]+1]


# Define post_last_updated() function
def post_last_updated(
    admin_df: pd.DataFrame
):
    """
    FSD DASHBOARD - Last Updated Date
    * st.sidebar.caption(f"Results based on system data as of {latest_date}.")

    Args:
        admin_df : pd.DataFrame // fsd_admin
    
    Returns:
        latest_date : Most recent 'monthyr' (most recent FSD reported month)
    """

    try:
        df = admin_df.copy()
        df["MonthYr"] = pd.to_datetime(df["MonthYr"], format="%Y-%m-%d", errors="coerce")
    except KeyError:
        latest_date = "N/A"
    else:
        latest_date = df["MonthYr"].max()
        latest_date = latest_date.strftime("%B %Y") # "%A, %B %d, %Y"
    # finally:

    # Returns latest ref_date by JCPAO
    return latest_date

# Define 
# --- FSD Stats ---

# --- Streamlit sidebar --- 

with st.sidebar:
    st.title("Jackson County Prosecuting Attorney's Office")
    st.write("**Family Support Division (FSD)**")
    st.write("Welcome to the FSD Dashboard! Please use the interactive widgets below to explore the dashboard.")
    st.divider()
    initiate_widgets(color="green")
    st.divider()
    st.caption(f"Results based on system data as of {post_last_updated(ADMIN)}. FSD dashboard data is updated monthly.")


st.dataframe(st.session_state["fsd_admin"])