"""
data/kaggle_format_sample.py
─────────────────────────────
Simulates the exact column structure of the 3 main Kaggle Egyptian datasets.
Used for testing the CSV mapper WITHOUT needing Kaggle credentials.

Run this to generate test CSVs, then pass them through real_data_fetcher.py:
    python data/kaggle_format_sample.py
    python data/real_data_fetcher.py --source csv --file data/raw/olx_format.csv
"""

import pandas as pd
import numpy as np
from pathlib import Path

OUTPUT = Path(__file__).parent / "raw"
OUTPUT.mkdir(exist_ok=True)

rng = np.random.default_rng(42)

# ── Dataset 1: OLX-style (mohammedaltet/egypt-houses-price) ───────────────
# Real columns from this dataset: price, area, bedrooms, bathrooms,
# type, location, furnished, level, payment_option, delivery_term
def make_olx_dataset(n=200):
    zones = ["New Cairo", "Heliopolis", "Maadi", "Sheikh Zayed",
             "6th October", "Shorouk", "Nasr City", "Zamalek", "Dokki"]
    types = ["Apartment", "Villa", "Duplex", "Penthouse", "Studio", "Townhouse"]
    furnished = ["Furnished", "Unfurnished", "Semi-Furnished"]
    payment = ["Cash", "Installments", "Both"]

    zone_arr = rng.choice(zones, n)
    type_arr = rng.choice(types, n, p=[0.55, 0.08, 0.08, 0.05, 0.12, 0.12])
    beds = rng.integers(0, 6, n)

    base_price = {
        "New Cairo": 6_000_000, "Heliopolis": 3_500_000, "Maadi": 4_000_000,
        "Sheikh Zayed": 5_000_000, "6th October": 2_500_000, "Shorouk": 1_800_000,
        "Nasr City": 2_800_000, "Zamalek": 9_000_000, "Dokki": 4_200_000,
    }
    prices = np.array([base_price[z] for z in zone_arr])
    prices = prices * (0.5 + beds * 0.3) * rng.uniform(0.8, 1.4, n)
    prices = prices.round(-4)

    areas = (beds * 40 + 60 + rng.uniform(-20, 40, n)).clip(40, 500).round()

    df = pd.DataFrame({
        "price": prices.astype(int),
        "area": areas.astype(int),
        "bedrooms": beds,
        "bathrooms": np.clip(beds // 2 + 1, 1, 5),
        "type": type_arr,
        "location": zone_arr,
        "furnished": rng.choice(furnished, n),
        "level": rng.integers(0, 15, n),
        "payment_option": rng.choice(payment, n),
        "delivery_term": rng.choice(["Ready", "1 Year", "2 Years", "3 Years"], n),
    })
    return df


# ── Dataset 2: Aqarmap-style (hassankhaled21/egyptian-real-estate-listings) ─
# Real columns: title, price, price_per_meter, area, rooms, bathrooms,
# floor, compound, city, district, property_type, finishing, amenities
def make_aqarmap_dataset(n=300):
    cities = ["New Cairo", "North Coast", "Sheikh Zayed", "New Capital",
              "Maadi", "Heliopolis", "6th October", "Zamalek", "Shorouk"]
    compounds = {
        "New Cairo": ["Hyde Park", "Mountain View", "Mivida", "Palm Hills NC"],
        "North Coast": ["Marassi", "Hacienda Bay", "Fouka Bay", "La Vista Ray"],
        "Sheikh Zayed": ["Sodic West", "Westown", "Palm Hills Oct", "Allegria"],
        "New Capital": ["IL Bosco", "Midtown Solo", "Haptown", "Capital Heights"],
        "Maadi": ["Standalone", "Maadi Degla"],
        "Heliopolis": ["Standalone", "Bayt Al Watan"],
        "6th October": ["Swan Lake", "Zayed City"],
        "Zamalek": ["Standalone"],
        "Shorouk": ["Bella Vista", "Green Valley"],
    }
    property_types = ["Apartment", "Villa", "Chalet", "Townhouse", "Studio", "Penthouse"]
    finishing_opts = ["Fully Finished", "Semi Finished", "Core & Shell"]

    city_arr = rng.choice(cities, n)
    compound_arr = np.array([rng.choice(compounds[c]) for c in city_arr])
    prop_type = rng.choice(property_types, n, p=[0.45, 0.12, 0.10, 0.12, 0.12, 0.09])

    base_psm = {
        "New Cairo": 47000, "North Coast": 75000, "Sheikh Zayed": 43000,
        "New Capital": 39000, "Maadi": 38000, "Heliopolis": 29000,
        "6th October": 28000, "Zamalek": 78000, "Shorouk": 21000,
    }
    psm = np.array([base_psm[c] for c in city_arr]) * rng.uniform(0.7, 1.4, n)
    rooms = rng.integers(0, 6, n)
    area = (rooms * 45 + 55 + rng.uniform(-15, 35, n)).clip(35, 500).round()
    price = (psm * area).round(-3)

    df = pd.DataFrame({
        "title": [f"{pt} for sale in {ci}" for pt, ci in zip(prop_type, city_arr)],
        "price": price.astype(int),
        "price_per_meter": psm.round(0).astype(int),
        "area": area.astype(int),
        "rooms": rooms,
        "bathrooms": np.clip(rooms // 2 + 1, 1, 5),
        "floor": rng.integers(0, 20, n),
        "compound": compound_arr,
        "city": city_arr,
        "district": city_arr,
        "property_type": prop_type,
        "finishing": rng.choice(finishing_opts, n),
        "amenities": rng.choice(
            ["Pool,Gym,Security", "Security", "Pool,Security", "Gym,Security,Club"], n
        ),
        "developer": rng.choice(
            ["Emaar Misr", "Palm Hills", "Sodic", "Hyde Park", "Mountain View",
             "Private", "La Vista", "Tatweer Misr", "Hassan Allam"], n
        ),
        "delivery_year": rng.integers(2024, 2028, n),
        "payment_years": rng.integers(3, 12, n),
        "down_payment_pct": rng.choice([5, 10, 15, 20, 25, 30], n),
    })
    return df


# ── Dataset 3: Egypt property prices (mohammedaltet/egypt-property-prices) ─
# Columns: Price, Area, Bedrooms, Bathrooms, Location, Type, Floor, View
def make_property_prices_dataset(n=150):
    locations = [
        "New Cairo - 5th Settlement", "North Coast - Sahel",
        "Sheikh Zayed City", "New Administrative Capital",
        "Maadi", "Heliopolis", "6th of October", "Zamalek - Cairo",
    ]
    views = ["Sea View", "Garden View", "City View", "Street View", "Pool View", "Nile View"]
    types = ["Apartment", "Villa", "Chalet", "Penthouse", "Studio"]

    loc_arr = rng.choice(locations, n)
    view_arr = rng.choice(views, n, p=[0.12, 0.18, 0.35, 0.20, 0.08, 0.07])
    type_arr = rng.choice(types, n)
    beds = rng.integers(0, 5, n)
    area = (beds * 50 + 65 + rng.uniform(-20, 50, n)).clip(40, 450).round()

    base = 40_000
    price = base * area * rng.uniform(0.5, 2.5, n)
    price = price.round(-4)

    df = pd.DataFrame({
        "Price": price.astype(int),
        "Area": area.astype(int),
        "Bedrooms": beds,
        "Bathrooms": np.clip(beds, 1, 4),
        "Location": loc_arr,
        "Type": type_arr,
        "Floor": rng.integers(0, 18, n),
        "View": view_arr,
        "Finishing": rng.choice(["Fully Finished", "Semi Finished", "Not Finished"], n),
    })
    return df


if __name__ == "__main__":
    ds1 = make_olx_dataset(200)
    ds2 = make_aqarmap_dataset(300)
    ds3 = make_property_prices_dataset(150)

    p1 = OUTPUT / "olx_format.csv"
    p2 = OUTPUT / "aqarmap_format.csv"
    p3 = OUTPUT / "property_prices_format.csv"

    ds1.to_csv(p1, index=False)
    ds2.to_csv(p2, index=False)
    ds3.to_csv(p3, index=False)

    print("Generated 3 test datasets matching real Kaggle column structures:\n")
    print(f"  1. OLX format       → {p1}  ({len(ds1)} rows)")
    print(f"     Columns: {list(ds1.columns)}\n")
    print(f"  2. Aqarmap format   → {p2}  ({len(ds2)} rows)")
    print(f"     Columns: {list(ds2.columns)}\n")
    print(f"  3. Property prices  → {p3}  ({len(ds3)} rows)")
    print(f"     Columns: {list(ds3.columns)}\n")
    print("Test the CSV mapper:")
    print(f"  python data/real_data_fetcher.py --source csv --file {p2}")
