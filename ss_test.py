import streamlit as st
from pathlib import Path
from datetime import datetime
from datetime import date
import pandas as pd

from read_data import RCVD, FLD, NTFLD, DISP, AGENCIES, MSHP_CODES

# TODO: add mshp codes to neonDB
# TODO: add police agencies to neonDB?
# TODO: figure out attorney karpel names?
# TODO: update_df() callback? 
# TODO: display message 
# 

# --- Import MSHP Codebook ---

def import_codebook(file_path: str = "assets/data/MSHP_2025_11_14.csv") -> pd.DataFrame:
    col_order = [
        "Charge Code",
        "Statute",
        "Severity",
        "Classification",
        "Offense Description (abridged)",
        "NCIC Category Code",
        "NCIC Category",
        "JCPAO Category Code",
        "JCPAO Category",
        "Legacy Code",
    ]
    df = pd.read_csv(
        Path(file_path),
        header=0,
        names=[
            "Charge Code",
            "Severity",
            "Classification",
            "Offense Description (abridged)",
            "MSHP Code",
            "NCIC Category Code",
            "Statute",
            "Offense Description (unabridged)",
            "OSCA Category",
            "Severity-Class Rank",
            "NCIC Category",
            "Legacy Code",
            "JCPAO Category",
            "JCPAO Category Code",
            "DV",
            "Harrassment",
            "Stalking",
            "Already exists?"
        ],
        usecols=col_order,
        encoding="utf-8"
    )

    return df[col_order]

MSHP_CODEBOOK = import_codebook()

# init session state


def initialize_dates():

    today = pd.Timestamp.now()
    today_year = today.year # int 
    today_quarter = today.quarter # int 
    today_month = today.month # int 
    today_week = today.week # int 
    today_day = today.day # int 
    today_date = today.date() # datetime.date object

    # FSD only
    year_range = pd.period_range(start="2014", end=today_date, freq="Y")
    month_range = pd.period_range(start="2014", end=today_date, freq="M")
    quarter_range = pd.period_range(start="2014", end=today_date, freq="Q")
    week_range = pd.period_range(start="2014", end=today_date, freq="W") # Mon - Sun (like Shoot Review)

    return today, today_year, today_quarter, today_month, today_week, today_day, today_date

# Initialize dates using function
today, today_year, today_quarter, today_month, today_week, today_day, today_date = initialize_dates()


# user input filter 
def initiate_session_state(
    agency_filter: str = "All",
    any_charge_filter: str = "All",
    lead_charge_filter: str = "All",
    def_race_filter: str = "All",
    def_sex_filter: str = "All",
    date_range: tuple = (date(year=today_year-1, month=today_month, day=today_day), today_date),
    period_view: str = "M",
    fsd_period_range: tuple = (),
    apa_filter: str = "All"
):
    """
    Default session state for dashboards should be the last 12 months (monthly)
    
    """

    # initialize data source 

    # view by date range
    if "date_range" not in st.session_state:
        st.session_state["date_range"] = date_range

    # [DASHBOARD/FSD] view by period ()
    if "period_view" not in st.session_state:
        st.session_state["period_view"] = period_view # '2': Monthly (M)

    # [FSD ONLY] period range 
    if "fsd_period_range" not in st.session_state:
        st.session_state["fsd_period_range"] = fsd_period_range

    # [INTERNAL ONLY] filter by attorney 
    if "apa_filter" not in st.session_state:
        st.session_state["apa_filter"] = apa_filter

    # filter by police agency
    if "agency_filter" not in st.session_state:
        st.session_state["agency_filter"] = agency_filter

    # filter by charge category 
    if "any_charge_filter" not in st.session_state:
        st.session_state["any_charge_filter"] = any_charge_filter

    # filter by lead charge category? 
    if "lead_charge_filter" not in st.session_state:
        st.session_state["lead_charge_filter"] = lead_charge_filter

    # filter by def race & ethnicity 
    if "def_race_filter" not in st.session_state:
        st.session_state["def_race_filter"] = def_race_filter

    # filter by def sex
    if "def_sex_filter" not in st.session_state:
        st.session_state["def_sex_filter"] = def_sex_filter

# callback functions 
# Define update_df() function
def update_df():

    """
    # Initialize DFs
    dfs = [RCVD, FLD, NTFLD, DISP] # Perform filtering on all four DFs
    st.session_state["data"] = [] # Reset st.session_state.data
    df_counter = 0

    # Iterate over each DF one by one
    for df in dfs:

        # Filter by selected Date Range
        if isinstance(st.session_state["date_range_filter"], tuple):

            # Filter if a date range has been established 2-len tuple
            if len(st.session_state["date_range_filter"])==2:

                # RCVD
                if df_counter == 0:
                    df = df.loc[
                        (df["ref_date"].dt.date >= st.session_state["date_range_filter"][0]) & 
                        (df["ref_date"].dt.date <= st.session_state["date_range_filter"][1])
                    ].copy().reset_index(drop=True)

                # FLD
                elif df_counter == 1:
                    df = df.loc[
                        (df["earliest_fld_date"].dt.date >= st.session_state["date_range_filter"][0]) & 
                        (df["earliest_fld_date"].dt.date <= st.session_state["date_range_filter"][1])
                    ].copy().reset_index(drop=True)

                # NTFLD 
                elif df_counter == 2:
                    df = df.loc[
                        (df["earliest_ntfld_date"].dt.date >= st.session_state["date_range_filter"][0]) & 
                        (df["earliest_ntfld_date"].dt.date <= st.session_state["date_range_filter"][1])
                    ].copy().reset_index(drop=True)

                # DISP
                elif df_counter == 3:
                    df = df.loc[
                        (df["earliest_disp_date"].dt.date >= st.session_state["date_range_filter"][0]) & 
                        (df["earliest_disp_date"].dt.date <= st.session_state["date_range_filter"][1])
                    ].copy().reset_index(drop=True)

            # Else warning
            elif len(st.session_state["date_range_filter"])==1:
                st.warning("Make sure both a **start** and **end** date have been entered to filter the data accordingly.", icon="⚠️", width="stretch")
                st.stop()

        # Filter by Period 
        if st.session_state["period_freq_filter"]:
            #RCVD
            if df_counter==0:
                df["period"] = df["ref_date"].dt.to_period(freq=st.session_state["period_freq_filter"])

            #FLD
            elif df_counter==1:
                df["period"] = df["earliest_fld_date"].dt.to_period(freq=st.session_state["period_freq_filter"])

            #NTFLD
            elif df_counter==2:
                df["period"] = df["earliest_ntfld_date"].dt.to_period(freq=st.session_state["period_freq_filter"])

            #DISP
            elif df_counter==3:
                df["period"] = df["earliest_disp_date"].dt.to_period(freq=st.session_state["period_freq_filter"])
        
        # Filter by selected MSHP Charge Code Category
        if st.session_state["charge_category_filter"] != "All":
            charge_type = st.session_state["charge_category_filter"] if st.session_state["charge_category_filter"].upper()=="ESCAPE" else st.session_state["charge_category_filter"].lower().replace(" ", "_")
            df = df.loc[df[charge_type]].copy().reset_index(drop=True)
            # col_names = [col_name.upper() if col_name.upper()=="ESCAPE" else col_name.lower().replace(" ", "_") for col_name in st.session_state["charge_category_filter"]]
            # df = df.loc[df[col_names].any(axis=1)].copy().reset_index(drop=True)

        # Filter by selected Referring Police Agency
        if st.session_state["police_agency_filter"] != "All":
            df = df.loc[df["agency_name"]==st.session_state["police_agency_filter"]].copy().reset_index(drop=True)

        # # Filter by selected Def / Sus Race
        # if st.session_state["def_race_filter"] != "All": 
        #     df = df.loc[df["def_race"]==st.session_state["def_race_filter"]].copy().reset_index(drop=True)

        # # Filter by selected Def / Sus Gender 
        # if st.session_state["def_sex_filter"] != "All":
        #     df = df.loc[df["def_sex"]==st.session_state["def_sex_filter"]].copy().reset_index(drop=True)

        # +1 counter
        df_counter += 1

        # Append to DFs list 
        st.session_state["data"].append(df)"""

    return True

# Reset filters button
def reset_filters():
    st.session_state["date_range"] = (date(year=today_year-1, month=today_month, day=today_day), today_date) # Date Range
    st.session_state["period_view"] = "M"
    st.session_state["agency_filter"] = "All" # Referring Police Agencies
    st.session_state["any_charge_filter"] = "All" # MSHP Charge Code Categories
    st.session_state["lead_charge_filter"] = "All"
    st.session_state["def_race_filter"] = "All"
    st.session_state["def_sex_filter"] = "All"
    
    # st.session_state["def_race_filter"] = "All" # Def/Sus race
    # st.session_state["def_sex_filter"] = "All" # Def/Sus gender
    
    # Run update_df callback to reset data
    update_df()

def initiate_widgets(
    enable_date_range: bool = True,
    enable_period_view: bool = True,
    enable_any_charge: bool = True,
    enable_lead_charge: bool = True,
    enable_agency: bool = True,
    enable_def_race: bool = True,
    enable_def_sex: bool = True,
    color: str = "violet"
):

    with st.expander(
        "**Dashboard Filters**", 
        expanded=True
    ):

        with st.form(
            "sidebar_filters", 
            clear_on_submit=False, 
            enter_to_submit=True, 
            border=False, 
            width="stretch", 
            height="content"
        ):

            ## Date range
            # Date range filter: (a) last 12 months; (b) year / current year ytd (default); (c) month; (d) quarterly (q1: jan-mar / q2: apr-jun / q3: jul-sept / q4: oct-dec); (e) date
            if enable_date_range: 
                date_range = st.date_input( # start_date, end_date
                    f":{color}-background[:{color}[**Date Range**] 📆]",
                    # value=, # last 12 months -- see init session_state
                    min_value=date(2016, 1, 1),
                    max_value=today_date,
                    key="date_range",
                    help="Available dashboard data begins from 2016 onwards. Select the date range to filter the data.",
                    # on_change=update_df,
                    format="MM/DD/YYYY",
                    disabled=not enable_date_range,
                    label_visibility="visible",
                    width="stretch"
                )

            ## Period view 
            # Period view filter: 'Y' / 'M' / 'Q' / 'W' / 'D'

            period_dict = { 
                "Y": "Annually",
                "Q": "Quarterly",
                "M": "Monthly",
                "W": "Weekly",
                "D": "Daily" # calendar day freq
            }

            if enable_period_view:
                period_view = st.selectbox(
                    f":{color}-background[:{color}[**Period View**] ⏳]",
                    options=period_dict.keys(),
                    # index=0,
                    format_func=lambda x: period_dict[x],
                    key="period_view",
                    help="Select the time period/frequency by which to view the data.",
                    # on_change=update_df,
                    placeholder=None,
                    disabled=not enable_period_view,
                    label_visibility="visible",
                    accept_new_options=False,
                    width="stretch"
                )

            ## Any Charge Type (any vs. lead)
            if enable_any_charge:
                codes_list = sorted(MSHP_CODEBOOK["JCPAO Category"].unique().tolist())
                codes_list.insert(0, "All")
                # filter by LEAD charge category / offense type
                filter_category = st.selectbox(
                    f":{color}-background[:{color}[**Any Charge Category ^**] 📖]",
                    options=codes_list,
                    # index=0,
                    # format_func=None,
                    key="any_charge_filter",
                    help="Select the charge type to filter the data. Cases with any charge belonging to the selected charge type will be included.",
                    # on_change=update_df,
                    placeholder=None,
                    disabled=not enable_any_charge,
                    label_visibility="visible",
                    accept_new_options=False,
                    width="stretch"
                )

            ## Lead Charge Type
            if enable_lead_charge:
                codes_list = sorted(MSHP_CODEBOOK["JCPAO Category"].unique().tolist())
                codes_list.insert(0, "All")
                # filter by ANY charge category / offense type
                filter_category = st.selectbox(
                    f":{color}-background[:{color}[**Lead Charge Category ^**] 📖]",
                    options=codes_list,
                    # index=0,
                    # format_func=None,
                    key="lead_charge_filter",
                    help="Select the charge type to filter the data. Cases with its lead charge belonging to the selected charge type will be included.",
                    # on_change=update_df,
                    placeholder=None,
                    disabled=not enable_lead_charge,
                    label_visibility="visible",
                    accept_new_options=False,
                    width="stretch"
                )

            ## Referring police agency

            agency_dict = { 
                "All": "All agencies",
                "Blue Springs PD": "Blue Springs PD", 
                "Buckner PD": "Buckner PD",
                "Grain Valley PD": "Grain Valley PD",
                "Grandview PD": "Grandview PD",
                "Greenwood PD": "Greenwood PD",
                "Independence PD": "Independence PD",
                "Jackson County Sheriff": "Jackson County Sheriff", 
                "JCDTF": "Jackson County Drug Task Force", # (JCDTF)
                "KCPD": "KCPD", 
                "Lake Lotawana PD": "Lake Lotawana PD",
                "Lake Tapawingo PD": "Lake Tapawingo PD",
                "Lee's Summit PD": "Lee's Summit PD",
                "Lone Jack PD": "Lone Jack PD",
                "Missouri State Highway Patrol": "Missouri State Highway Patrol", # MSHP
                "Oak Grove PD": "Oak Grove PD",
                "Raytown PD": "Raytown PD",
                "Sugar Creek PD": "Sugar Creek PD",
                "Other In-County": "Other In-County Agencies",
                "Other In-State": "Other In-State Agencies",
                "Out-of-State": "Out-of-State Agencies",
                "State Agencies": "State Agencies",
                "Federal Agencies": "Federal Agencies",
                "Other": "Other Agencies"
            }

            # filter by referring police agency
            if enable_agency:
                filter_police = st.selectbox(
                    f":{color}-background[:{color}[**Referring Police Agency**] 🚔]",
                    options=agency_dict.keys(),
                    # index=0,
                    format_func=lambda x: agency_dict[x],
                    key="agency_filter",
                    help="Select the police agency to filter the data.",
                    # on_change=update_df,
                    placeholder="All",
                    disabled=not enable_agency,
                    label_visibility="visible",
                    accept_new_options=False,
                    width="stretch"
                )

            ## def race

            def_race_dict = { # based on race values in Karpel
                "All": "All",
                "A": "Asian",
                "B": "Black / African American",
                "H": "Hispanic / Latino",
                "I": "Native American / Alaska Native",
                "M": "Multiple",
                "P": "Pacific Islander",
                "W": "White (Non-Latino) / Caucasian",
                "U": "Unknown"
            }

            if enable_def_race:

                filter_def_race = st.selectbox(
                    label=f":{color}-background[:{color}[**Defendant Race/Ethnicity**] 👤]",
                    options=def_race_dict.keys(),
                    # index=0,
                    format_func=lambda x: def_race_dict[x],
                    key="def_race_filter",
                    help="Select defendants' race to filter the data.",
                    # on_change=update_df,
                    placeholder="Select race to filter",
                    disabled=not enable_def_race,
                    label_visibility="visible",
                    accept_new_options=False,
                    width="stretch"
                )

            # def sex
            def_sex_dict = {
                "All" : "All",
                "F": "Female",
                "M": "Male",
                "O": "Other",
                "U": "Unknown"
            }

            if enable_def_sex:
                filter_def_sex = st.selectbox(
                    label=f":{color}-background[:{color}[**Defendant Sex**] 🚻]",
                    options=def_sex_dict.keys(),
                    # index=0,
                    format_func=lambda x: def_sex_dict[x],
                    key="def_sex_filter",
                    help="Select defendants' sex to filter the data.",
                    # on_change=update_df,
                    placeholder="Select gender to filter",
                    disabled=not enable_def_sex,
                    label_visibility="visible",
                    accept_new_options=False,
                    width="stretch"
                )

            st.form_submit_button(
                label="Apply filters",
                icon=":material/filter_alt:",
                # disabled=disabled,
                on_click=update_df,
                type="primary",
                width="stretch"
            )

    # Reset filters 
    st.write(" ")
    refresh = st.button(
        label="Reset Filters",
        key="reset_filter",
        help="Resets filters above and returns dashboard to original display.",
        on_click=reset_filters,
        type="secondary",
        icon="🔄",
        # disabled=disabled,
        width="stretch"
    )

    st.divider()

    st.caption(
        """
        ^ Charge codes are manually grouped into unique categories established by the Office's Crime Strategies Unit. 
        The categories were derived from the National Crime Information Center (NCIC), a database maintained by 
        the FBI that provides law enforcement agencies across the US access to crime data. The NCIC has established 
        a uniform classification sytem, which has also been adopted by the Missouri State Highway Patrol in the maintenance 
        of the state criminal charge code.
        """
    ) # https://www.mshp.dps.missouri.gov/CJ08Client/Home/ChargeCode


# init session state 
initiate_session_state()

st.write(f"Page session state:\n")
st.write(st.session_state)

# --- Streamlit sidebar --- 

with st.sidebar:
    st.title("Jackson County Prosecuting Attorney's Office")
    st.write("**Family Support Division (FSD)**")
    st.write("Welcome to the FSD Dashboard! Please use the interactive widgets below to explore the dashboard.")
    st.divider()
    initiate_widgets() # color="green")
    st.divider()
    # st.caption(f"Results based on system data as of {post_last_updated(ADMIN)}. FSD dashboard data is updated monthly.")


def display_filter(date_tuple: tuple = st.session_state["date_range"]):
    "Dashboard data comprises "

    # Date range 
    start_date = date_tuple[0]
    end_date = date_tuple[1]
    start_date_info = f"{start_date.strftime('%B')} {start_date.day}, {start_date.year}"
    end_date_info = f"{end_date.strftime('%B')} {end_date.day}, {end_date.year}"

    # Period view 
    period_dict = {
        "Y": "Annually",
        "Q": "Quarterly",
        "M": "Monthly",
        "W": "Weekly",
        "D": "Daily" # calendar day freq
    }

    # Agency 

    # 

    st.info(
        f"""
        Dashboard data comprises 
        {st.session_state['any_charge_filter']}
        """
    )

    st.session_state["date_range"] = (date(year=today_year-1, month=today_month, day=today_day), today_date) # Date Range
    st.session_state["period_view"] = "M"
    st.session_state["agency_filter"] = "All" # Referring Police Agencies
    st.session_state["any_charge_filter"] = "All" # MSHP Charge Code Categories
    st.session_state["lead_charge_filter"] = "All"
    st.session_state["def_race_filter"] = "All"
    st.session_state["def_sex_filter"] = "All"


st.write(AGENCIES)
st.write(MSHP_CODES)
st.write(RCVD)
st.write(RCVD["agency_name"].unique())