import streamlit as st
from psycopg_pool import ConnectionPool
import psycopg
import pandas as pd
from datetime import date
from sqlalchemy import create_engine, text, Engine

# --- Local .env file ---
# from dotenv import load_dotenv
# import os
# load_dotenv(override=True)
# conn_string = os.getenv("DATABASE_URL")


# --- Initialize database connection pool ---

# PSYCOPG3 - Define get_database_session() 
@st.cache_resource
def get_database_session(database_url):
    try: 
        # Create a database session object that points to the URL.
        pool = ConnectionPool(
            database_url, 
            min_size=1, 
            max_size=10
        ) # Initialize connection pool
        return pool
    except psycopg.OperationalError as e:
        st.error(f"Network is blocking connection to the database server.\nPlease try again on a different network/internet connection, or reach out to admin at ujcho@jacksongov.org.\n{e}")
        return None

# SQLALCHEMY - Define get_engine()
@st.cache_resource
def get_engine(database_url):
    return create_engine(
        database_url, # st.secrets["sqlalchemy"]["database_url"]
        pool_size=10,
        max_overflow=5,
        pool_pre_ping=True,
        pool_timeout=60,
    )



# Establish NEON database connection (via sqlalchemy)
database_url = st.secrets["sqlalchemy"]["database_url"]

# Attempt connection
try:
    # db_connection = get_database_session(database_url)
    engine = get_engine(database_url)
except Exception as e:
    print(f"{e}")
    st.stop()


# --- PSYOPG3: Define function to read tables from Neon DB ---
@st.cache_data
def query_table_psycopg(sql_query: str, _connection: ConnectionPool) -> pd.DataFrame:
    if _connection is None:
        return pd.DataFrame()
    
    try:
        if isinstance(_connection, ConnectionPool):
            with _connection.connection() as conn:
                df = pd.read_sql(sql_query, conn)

        else:
            df = pd.read_sql(sql_query, _connection)

        return df
    
    except psycopg.OperationalError as e:
        st.error(f"Database query failed: {e}")
        return pd.DataFrame()

"""
# SQLALCHEMY: Read tables from NeonDB
@st.cache_data(ttl=3600, show_spinner="Loading data, please wait...")
def query_table(sql_query: str, _engine: Engine = engine) -> pd.DataFrame:
    if _engine is None:
        return pd.DataFrame()

    try:
        if isinstance(_engine, Engine):
            return pd.read_sql(sql_query, _engine)

        else:
            return pd.read_sql(sql_query, _engine)

    except Exception as e:
        st.error(f"Database query failed: {e}")
        return pd.DataFrame()
"""

# SQLALCHEMY: Read tables from NeonDB
@st.cache_data(ttl=3600, show_spinner="Loading data, please wait...")
def query_table(
    sql_query: str,
    date_col: str | None = None,
    start_date: date = date(2014, 1, 1),
    _engine: Engine = engine,
) -> pd.DataFrame:
    if _engine is None:
        return pd.DataFrame()

    try:
        if date_col is None:
            return pd.read_sql(text(sql_query), _engine)

        filtered = text(f'SELECT * FROM ({sql_query}) AS t WHERE t."{date_col}" >= :start_date')
        return pd.read_sql(filtered, _engine, params={"start_date": start_date})

    except Exception as e:
        st.error(f"Database query failed: {e}")
        return pd.DataFrame()


# --- Filter FLD pbk_num from NTFLD df ---
@st.cache_data(ttl=3600, show_spinner="Loading data, please wait...")
def filter_ntfld(ntfld: pd.DataFrame, fld: pd.DataFrame) -> pd.DataFrame:
    fld_cases = fld['pbk_num'].unique().tolist()
    return ntfld[~ntfld['pbk_num'].isin(fld_cases)]


# Query tables 
"""RCVD = query_table("SELECT * FROM karpel_rcvd")
FLD = query_table("SELECT * FROM karpel_fld")
NTFLD = filter_ntfld(query_table("SELECT * FROM karpel_ntfld"), FLD)
DISP = query_table("SELECT * FROM karpel_disp")"""


RCVD = query_table("SELECT * FROM karpel_rcvd", date_col="ref_date")
FLD = query_table("SELECT * FROM karpel_fld", date_col="earliest_fld_date")
NTFLD = query_table("SELECT * FROM karpel_ntfld", date_col="earliest_ntfld_date")
DISP = query_table("SELECT * FROM karpel_disp", date_col="earliest_disp_date")

AGENCIES = query_table("SELECT * FROM agencies")
MSHP_CODES = query_table("SELECT * FROM mshp_charge_codes")