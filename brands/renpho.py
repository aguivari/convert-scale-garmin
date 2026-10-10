# support functions for renpho scales
# so timestamp and field names can be processed

from datetime import datetime
from utils import get_physique_rating
import pandas as pd


def _normalize_column_name(value):
    if value is None or pd.isna(value):
        return ""
    return ''.join(ch for ch in str(value).lower() if ch.isalnum())


def _lookup_value(row, *candidates):
    for key, value in row.items():
        if key is None or pd.isna(key):
            continue
        normalized_key = _normalize_column_name(key)
        for candidate in candidates:
            if normalized_key == _normalize_column_name(candidate):
                return value

    missing = ', '.join(candidates)
    raise KeyError(f"Could not find any of: {missing}")


def convert_to_utc_datetime(date_str, time_str):
    clean_date = str(date_str).strip()
    clean_time = str(time_str).strip()

    for fmt in ("%d/%m/%Y %H:%M:%S", "%Y.%m.%d %H:%M:%S", "%Y/%m/%d %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(f"{clean_date} {clean_time}", fmt)
        except ValueError:
            continue

    for fmt in ("%d/%m/%Y", "%Y.%m.%d", "%Y/%m/%d", "%Y-%m-%d"):
        try:
            return datetime.strptime(clean_date, fmt)
        except ValueError:
            continue

    raise ValueError(f"Unsupported Renpho date format: {date_str!r} {time_str!r}")


def process_row(row, gender):
    date = convert_to_utc_datetime(_lookup_value(row, 'Date'), _lookup_value(row, 'Time'))

    fat = float(_lookup_value(row, 'Body Fat(%)', 'Body Fat Percentage(%)'))
    muscle_pct = float(_lookup_value(row, 'Skeletal Muscle(%)', 'Skeletal Muscle Percentage(%)', 'Muscle Percentage(%)'))
    hydration = float(_lookup_value(row, 'Body Water(%)', 'Body Water Percentage(%)'))

    data = {
        'muscle_pct': muscle_pct,
        'timestamp': date,
        'weight': float(_lookup_value(row, 'Weight(kg)')),
        'percent_fat': fat,
        'percent_hydration': hydration,
        'visceral_fat_rating': int(float(_lookup_value(row, 'Visceral Fat'))),
        'muscle_mass': float(_lookup_value(row, 'Muscle Mass(kg)', 'Skeletal Muscle Mass (kg)')),
        'bone_mass': float(_lookup_value(row, 'Bone Mass(kg)')),
        'metabolic_age': int(float(_lookup_value(row, 'Metabolic Age'))),
        'bmi': float(_lookup_value(row, 'BMI')),
    }

    p_rating = _lookup_value(row, 'Body Type')
    if p_rating == '--' or pd.isna(p_rating):
        p_rating = get_physique_rating(fat, muscle_pct, gender)
    data['physique_rating'] = p_rating

    return data
