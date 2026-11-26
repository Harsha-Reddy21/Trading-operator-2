
import streamlit as st
import pandas as pd
import requests
import time
import pytz
import os
from datetime import datetime

from shoonya_login import shoonya_login, get_results, get_option_data
from get_df import get_data


# ============================================================
# REQUEST TIMEOUT
# ============================================================

_orig_post = requests.post

def _post_with_timeout(*args, **kwargs):
    kwargs.setdefault("timeout", (5, 15))
    return _orig_post(*args, **kwargs)

requests.post = _post_with_timeout


# ============================================================
# RETRY HELPER
# ============================================================

RETRYABLE = (
    requests.exceptions.RequestException,
    ConnectionError,
    TimeoutError
)

def retry(func, *args, retries=3, base_delay=2, label="", **kwargs):
    """
    Retries API calls with exponential backoff.
    Returns None if all attempts fail.
    """

    for attempt in range(1, retries + 1):

        try:
            result = func(*args, **kwargs)

            if result is not None and result is not False and len(result) > 0:
                return result

            print(
                f"[retry] {label or func.__name__}: "
                f"empty result (attempt {attempt}/{retries})"
            )

        except RETRYABLE as e:

            print(
                f"[retry] {label or func.__name__}: "
                f"{type(e).__name__}: {e} "
                f"(attempt {attempt}/{retries})"
            )

        if attempt < retries:
            time.sleep(base_delay * 2 ** (attempt - 1))

    print(f"[retry] {label or func.__name__}: gave up after {retries} attempts")

    return None


# ============================================================
# STREAMLIT INPUT FORM
# ============================================================

st.set_page_config(
    page_title="Shoonya Options Data",
    layout="wide"
)

st.title("Shoonya Options Data")

with st.form("shoonya_login_form"):

    super_token = st.text_input(
        "Enter your Shoonya supertoken",
        type="password"
    )

    expiry_date = st.text_input(
        "Enter option expiry date",
        placeholder="Enter expiry date in the required API format"
    )

    submitted = st.form_submit_button("Submit")


# Do not proceed until the form is submitted.
if not submitted:
    st.info("Enter your supertoken and expiry date to continue.")
    st.stop()


# Validate both inputs.
if not super_token.strip() or not expiry_date.strip():

    st.error("Both supertoken and expiry date are required.")
    st.stop()


super_token = super_token.strip()
expiry_date = expiry_date.strip()


# ============================================================
# SHOONYA LOGIN
# ============================================================

st.info("Connecting to Shoonya...")

try:
    api = shoonya_login(super_token)

except Exception as e:
    st.error(f"Shoonya login failed: {e}")
    st.stop()


if api is None:
    st.error("Shoonya login failed. Please check your supertoken.")
    st.stop()


st.success("Shoonya login successful!")

# Create options directory if it does not exist.
os.makedirs("options", exist_ok=True)


# ============================================================
# STRIKE PRICE HELPERS
# ============================================================

k = 0

def get_roundoff(number):

    rem = number % 50

    if rem > 37.5:
        low = number - rem + 50
        high = number - rem + 50

    elif rem < 12.5:
        low = number - rem
        high = number - rem

    else:
        low = number - rem
        high = number - rem + 50

    return low, high


def get_strike(number):

    rem = number % 100

    return number - rem + 100 if rem > 50 else number - rem


# ============================================================
# FETCH OPTION DATA
# ============================================================

def fetch_and_save(opt_type, i, base_strike, file_strike):

    results = retry(
        get_option_data,
        api,
        i,
        opt_type,
        base_strike,
        expiry_date,
        label=f"{opt_type} offset {i}"
    )

    if not results:
        return False

    pd.DataFrame(results).to_csv(
        f"options/{file_strike}{opt_type}.csv",
        index=False
    )

    return True


# ============================================================
# CONTINUOUS DATA FETCHING
# ============================================================

st.subheader("Live Options Data")

status_placeholder = st.empty()
data_placeholder = st.empty()

while True:

    ist = pytz.timezone("Asia/Kolkata")

    current_time = datetime.now(ist)

    print("Current time IST:", current_time)

    status_placeholder.info(
        f"Fetching market data... | {current_time.strftime('%d-%m-%Y %H:%M:%S')}"
    )

    # --------------------------------------------------------
    # FETCH NIFTY FUTURE DATA
    # --------------------------------------------------------

    nifty_data = retry(
        get_results,
        api,
        label="nifty future"
    )

    if not nifty_data:

        status_placeholder.warning(
            "Could not fetch Nifty data. "
            "Market may be closed or API may be unavailable. "
            "Retrying in 30 seconds..."
        )

        time.sleep(30)
        continue

    pd.DataFrame(nifty_data).to_csv(
        "options/nifty_future.csv",
        index=False
    )

    ltp = nifty_data[0]["intc"]

    print("Nifty LTP:", ltp)

    # --------------------------------------------------------
    # CALCULATE STRIKES
    # --------------------------------------------------------

    top = 4

    lower_strike, higher_strike = get_roundoff(
        int(float(ltp))
    )

    print("Lower strike:", lower_strike)
    print("Higher strike:", higher_strike)

    # --------------------------------------------------------
    # FETCH CE AND PE DATA
    # --------------------------------------------------------

    failed = []

    for i in range(-top, top + 1):

        # PE data
        if not fetch_and_save(
            "PE",
            i,
            higher_strike,
            higher_strike + i * 50
        ):
            failed.append(
                f"{higher_strike + i * 50}PE"
            )

        # CE data
        if not fetch_and_save(
            "CE",
            i,
            lower_strike,
            lower_strike - i * 50
        ):
            failed.append(
                f"{lower_strike - i * 50}CE"
            )

    if failed:

        status_placeholder.warning(
            f"Skipped (no data): {', '.join(failed)}"
        )

    # --------------------------------------------------------
    # GENERATE FINAL DATA
    # --------------------------------------------------------

    try:

        data = get_data(
            lower_strike,
            higher_strike
        )

        data_placeholder.dataframe(
            data,
            use_container_width=True
        )

        data.to_csv(
            "options/final_data.csv",
            index=False
        )

        print("Final data saved successfully.")

    except Exception as e:

        print("Error generating final data:", e)

        status_placeholder.error(
            f"Error generating final data: {e}"
        )

    # --------------------------------------------------------
    # WAIT BEFORE NEXT ITERATION
    # --------------------------------------------------------

    k += 1

    print("Completed iteration:", k)

    time.sleep(60)
