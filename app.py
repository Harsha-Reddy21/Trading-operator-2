import streamlit as st
import pandas as pd
import requests
import time
import pytz
from datetime import datetime

from shoonya_login import shoonya_login, get_results, get_option_data
from get_df import get_data

# ---------- Default timeout for NorenApi (it calls requests.post with none) ----------
_orig_post = requests.post
def _post_with_timeout(*args, **kwargs):
    kwargs.setdefault("timeout", (5, 15))  # (connect, read) seconds
    return _orig_post(*args, **kwargs)
requests.post = _post_with_timeout

# ---------- Retry helper ----------
RETRYABLE = (requests.exceptions.RequestException, ConnectionError, TimeoutError)

def retry(func, *args, retries=3, base_delay=2, label="", **kwargs):
    """
    Calls func(*args, **kwargs). Retries with exponential backoff if it raises a
    network error OR returns None / empty. Returns None if all attempts fail.
    """
    for attempt in range(1, retries + 1):
        try:
            result = func(*args, **kwargs)
            if result:  # not None, not empty list/dict
                return result
            print(f"[retry] {label or func.__name__}: empty result (attempt {attempt}/{retries})")
        except RETRYABLE as e:
            print(f"[retry] {label or func.__name__}: {type(e).__name__} (attempt {attempt}/{retries})")
        if attempt < retries:
            time.sleep(base_delay * 2 ** (attempt - 1))  # 2s, 4s, 8s...
    print(f"[retry] {label or func.__name__}: gave up after {retries} attempts")
    return None

# ---------- App ----------
st.title("Main Page")
st.write("Here are the results:")

super_token = st.text_input("Enter your Shoonya supertoken", type="password")
if not super_token.strip():
    st.info("Enter your Shoonya supertoken to continue.")
    st.stop()

expiry_date = st.date_input("Option expiry date", value=datetime(2026, 12, 01).date())
api = shoonya_login(super_token)
print('api', api)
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

def fetch_and_save(opt_type, i, base_strike, file_strike):
    results = retry(get_option_data, api, i, opt_type, base_strike, expiry_date,
                    label=f"{opt_type} offset {i}")
    if not results:
        return False
    pd.DataFrame(results).to_csv(f'options/{file_strike}{opt_type}.csv')
    return True

while True:
    ist = pytz.timezone('Asia/Kolkata')
    print('current_time_ist', datetime.now(ist))

    nifty_data = retry(get_results, api, label="nifty future")
    if not nifty_data:
        st.warning("Could not fetch Nifty data (market closed or API down). Retrying in 30s...")
        time.sleep(30)
        continue

    pd.DataFrame(nifty_data).to_csv("options/nifty_future.csv")
    ltp = nifty_data[0]['intc']
    print('ltp', ltp)

    top = 4 if k == 0 else 4

    lower_strike, higher_strike = get_roundoff(int(float(ltp)))
    print('lower_strike', lower_strike)

    failed = []
    for i in range(-top, top + 1):
        if not fetch_and_save('PE', i, higher_strike, higher_strike + i * 50):
            failed.append(f"{higher_strike + i * 50}PE")
        if not fetch_and_save('CE', i, lower_strike, lower_strike - i * 50):
            failed.append(f"{lower_strike - i * 50}CE")

    if failed:
        st.warning(f"Skipped (no data): {', '.join(failed)}")

    data = get_data(lower_strike, higher_strike)
    st.write(data)
    data.to_csv("options/final_data.csv")

    k += 1
    time.sleep(60)
