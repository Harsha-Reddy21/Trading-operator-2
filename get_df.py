import time
import numpy as np
import pandas as pd
from collections import defaultdict
from pandas.errors import EmptyDataError, ParserError

MAX_ROWS = 300
MIN_ROWS = 6  # shift(-1) + rolling(5) need some history

# suffix -> (option type, strike offset from the rounded strike)
LEGS = {
    'PE':  ('PE', 0),   'PE2': ('PE', 50),   'PE3': ('PE', 100),  'PE4': ('PE', -50),
    'CE':  ('CE', 0),   'CE2': ('CE', -50),  'CE3': ('CE', -100), 'CE4': ('CE', 50),
}
FIELDS = ['time', 'into', 'inth', 'intl', 'intc', 'intvwap', 'intv', 'intoi', 'v', 'oi']


def get_roundoff_series(series):
    return series.apply(lambda x: x + (50 - x % 50) if x % 50 > 25 else x - (x % 50))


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


def read_csv_retry(path, retries=3, delay=1):
    """Read a CSV, retrying on locked/partial files. Returns None if missing/empty."""
    for attempt in range(1, retries + 1):
        try:
            df = pd.read_csv(path)
            if not df.empty:
                return df
            print(f"[read_csv] {path}: empty (attempt {attempt}/{retries})")
        except FileNotFoundError:
            print(f"[read_csv] {path}: not found")
            return None  # retrying won't create it
        except (EmptyDataError, ParserError, PermissionError) as e:
            print(f"[read_csv] {path}: {type(e).__name__} (attempt {attempt}/{retries})")
        if attempt < retries:
            time.sleep(delay)
    return None


# ---------- Signal functions ----------
def new_position(row):
    if 0.69 < row['signal'] < 1.51:
        return 'New position'
    return '--'


def buy_sell_signal(row):
    if 0.33 < row['signal'] < 3:
        return row['base_signal']
    if row['intoi_CE3'] != 0:
        ratio = row['intoi_PE3'] / row['intoi_CE3']
        if 0.5 <= ratio <= 2:
            return row['base_signal']
    return ''


def current_signal(row):
    if 0.3 < row['signal_shifted'] < 3:
        if row['buy_sell'] == 'buy':
            difference = row['inth'] - row['into']
            close_difference = row['intc'] - row['into']
            if difference == 0:
                return 'sell'
            ratio = close_difference / difference
            if row['intc'] < row['into']:
                return 'sell'
            elif 0 < ratio < 0.4:
                return 'sell'
            return 'buy'
        else:
            difference = row['into'] - row['intl']
            close_difference = row['into'] - row['intc']
            if difference == 0:
                return 'buy'
            ratio = close_difference / difference
            if row['intc'] > row['into']:
                return 'buy'
            elif 0 < ratio < 0.4:
                return 'buy'
            return 'sell'
    return ''


# ---------- Build the table ----------
def manipulate_data(final_data):
    df = pd.DataFrame(final_data)
    df['time_PE'] = pd.to_datetime(df['time_PE'], format='%d-%m-%Y %H:%M:%S')

    df['CE_change_oi_perc'] = df['intoi_CE'] * 1000 / df['oi_CE'].shift(-1)
    df['PE_change_oi_perc'] = df['intoi_PE'] * 1000 / df['oi_PE'].shift(-1)
    df['combined_CE_oi_change'] = df['intoi_CE'] + df['intoi_CE2']
    df['combined_CE_total_oi'] = df['oi_CE'] + df['oi_CE2']
    df['combined_ce_volume'] = df['intv_CE'] + df['intv_CE2']
    df['combined_pe_volume'] = df['intv_PE'] + df['intv_PE2']
    df['combined_PE_oi_change'] = df['intoi_PE'] + df['intoi_PE2']
    df['combined_PE_total_oi'] = df['oi_PE'] + df['oi_PE2']
    df['single_difference'] = abs(df['PE_change_oi_perc'] - df['CE_change_oi_perc'])
    df['single_pcr'] = df['intv_PE'] / df['intv_CE']
    df['combined_CE_change_oi_perc'] = df['combined_CE_oi_change'] * 1000 / df['combined_CE_total_oi'].shift(-1)
    df['combined_PE_change_oi_perc'] = df['combined_PE_oi_change'] * 1000 / df['combined_PE_total_oi'].shift(-1)
    df['combined_difference'] = abs(df['combined_CE_change_oi_perc'] - df['combined_PE_change_oi_perc'])
    df['combined_pcr'] = df['combined_pe_volume'] / df['combined_ce_volume']

    df['combined_CE_change_oi_perc'] = df['combined_CE_change_oi_perc'].round(2)
    df['combined_PE_change_oi_perc'] = df['combined_PE_change_oi_perc'].round(2)
    df['CE_change_oi_perc'] = df['CE_change_oi_perc'].round(2)
    df['PE_change_oi_perc'] = df['PE_change_oi_perc'].round(2)
    df['single_difference'] = df['single_difference'].round(0)
    df['combined_difference'] = df['combined_difference'].round(0)
    df['combined_ce'] = df['combined_CE_change_oi_perc']
    df['combined_pe'] = df['combined_PE_change_oi_perc']

    df['cumulative_CE_change'] = df['intvwap_CE'] * df['intoi_CE'] + df['intvwap_CE2'] * df['intoi_CE2']
    df['cumulative_PE_change'] = df['intvwap_PE'] * df['intoi_PE'] + df['intvwap_PE2'] * df['intoi_PE2']
    df['cumulative_CE_total'] = df['intvwap_CE'] * df['oi_CE'] + df['intvwap_CE2'] * df['oi_CE2']
    df['cumulative_PE_total'] = df['intvwap_PE'] * df['oi_PE'] + df['intvwap_PE2'] * df['oi_PE2']
    df['cumulative_CE_perc'] = df['cumulative_CE_change'] * 1000 / df['cumulative_CE_total'].shift(-1)
    df['cumulative_PE_perc'] = df['cumulative_PE_change'] * 1000 / df['cumulative_PE_total'].shift(-1)  # fixed: was CE_change
    df['cumulative_difference'] = abs(df['cumulative_CE_perc'] - df['cumulative_PE_perc'])
    df['cumulative_pcr'] = df['cumulative_PE_total'] / df['cumulative_CE_total']

    df['cumulative_CE_perc'] = df['cumulative_CE_perc'].round(0)
    df['cumulative_PE_perc'] = df['cumulative_PE_perc'].round(0)
    df['cumulative_difference'] = df['cumulative_difference'].round(0)
    df['cumulative_pcr'] = df['cumulative_pcr'].round(2)

    df['ce_oi'] = df['intoi_CE']
    df['pe_oi'] = df['intoi_PE']
    df['combined_ce_oi'] = df['combined_CE_oi_change']
    df['combined_pe_oi'] = df['combined_PE_oi_change']
    df['Previous_5_Sum'] = df['combined_difference'].rolling(window=5, min_periods=1).mean()

    df['3_ce_oi'] = df['combined_ce_oi'] + df['intoi_CE3']
    df['3_pe_oi'] = df['combined_pe_oi'] + df['intoi_PE3']
    df['signal'] = (df['3_pe_oi'] / df['3_ce_oi']).replace([np.inf, -np.inf], np.nan).round(2)

    df['Position'] = df.apply(new_position, axis=1)

    # ASSUMPTION: 'buy_sell' needs a base direction, which wasn't defined anywhere in the
    # original code (get_option_signal is commented out). This mirrors assign_signal_oi:
    # CE OI change < PE OI change -> bullish -> 'buy'. Replace with your own logic.
    df['base_signal'] = np.where(df['combined_CE_change_oi_perc'] < df['combined_PE_change_oi_perc'],
                                 'buy', 'sell')
    df['buy_sell'] = df.apply(buy_sell_signal, axis=1)

    df['signal_shifted'] = df['signal'].shift(-1)
    df['current'] = df.apply(current_signal, axis=1)

    df.to_csv("options/final_data_full.csv")
    return df[['ltp', 'time_CE', 'buy_sell', 'intoi_CE3', 'intoi_PE3',
               '3_ce_oi', '3_pe_oi', 'signal', 'Position']]


def get_data(lower_strike, higher_strike):
    """Returns the result DataFrame, or None if there isn't enough data."""
    future_df = read_csv_retry("options/nifty_future.csv")
    if future_df is None:
        print("[get_data] nifty_future.csv unavailable")
        return None

    future_df = future_df[:500].reset_index(drop=True)
    future_df['rounded'] = get_roundoff_series(future_df['intc'])

    cache = {}  # each option file is read once per call

    def get_file(strike, kind):
        key = (strike, kind)
        if key not in cache:
            cache[key] = read_csv_retry(f"options/{strike}{kind}.csv")
        return cache[key]

    final_data = defaultdict(list)

    for k in range(min(MAX_ROWS, len(future_df))):
        roundoff = int(future_df['rounded'][k])

        rows = {}
        for suffix, (kind, offset) in LEGS.items():
            f = get_file(roundoff + offset, kind)
            if f is None or k >= len(f):
                rows = None
                print(f"[get_data] candle {k}: no data for {roundoff + offset}{kind}, stopping")
                break
            rows[suffix] = f.iloc[k]
        if rows is None:
            break  # keep only the contiguous newest rows

        ltp = future_df['intc'][k]
        lo, hi = get_roundoff(ltp)
        final_data['ltp'].append(ltp)
        for c in ('into', 'inth', 'intl', 'intc'):
            final_data[c].append(future_df[c][k])
        final_data['lower_strike'].append(lo)
        final_data['higher_strike'].append(hi)

        for suffix, (kind, offset) in LEGS.items():
            final_data[f'price_{suffix}'].append(roundoff)
            final_data[f'strike_{suffix}'].append(f"{roundoff + offset}{kind}")
            for fld in FIELDS:
                final_data[f'{fld}_{suffix}'].append(rows[suffix][fld])

    if len(final_data['ltp']) < MIN_ROWS:
        print(f"[get_data] only {len(final_data['ltp'])} usable rows, need {MIN_ROWS}")
        return None

    return manipulate_data(final_data)