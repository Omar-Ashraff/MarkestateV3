"""
data/sample_units.py
─────────────────────
50 realistic Egyptian real estate units dataset.

Sources of realism:
- Prices reflect 2024-2025 Egyptian market (post-devaluation EGP)
- Zones: New Cairo, North Coast, Sheikh Zayed, Maadi, Heliopolis, 6th October
- Developers: Emaar Misr, Mountain View, Hyde Park, Palm Hills, Sodic, Talaat Moustafa
- Payment plans: 5-10 yr installments common in Egypt
- Delivery: 2024-2027 range
"""

import pandas as pd

UNITS = [
    # ── New Cairo ─────────────────────────────────────────────────────────
    {"unit_id":"NC001","zone":"New Cairo","compound":"Mountain View iCity","type":"Studio",
     "area_sqm":55,"bedrooms":0,"bathrooms":1,"floor":3,"total_floors":10,
     "view":"Garden View","price_egp":2_100_000,"price_per_sqm":38_182,
     "delivery_year":2025,"payment_years":7,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Security","developer":"Mountain View"},

    {"unit_id":"NC002","zone":"New Cairo","compound":"Hyde Park","type":"1BR",
     "area_sqm":90,"bedrooms":1,"bathrooms":1,"floor":2,"total_floors":8,
     "view":"Garden View","price_egp":3_800_000,"price_per_sqm":42_222,
     "delivery_year":2025,"payment_years":8,"down_payment_pct":15,
     "finishing":"Fully-finished","amenities":"Pool,Gym,Club,Security","developer":"Hyde Park"},

    {"unit_id":"NC003","zone":"New Cairo","compound":"Sodic East","type":"2BR",
     "area_sqm":140,"bedrooms":2,"bathrooms":2,"floor":5,"total_floors":12,
     "view":"City View","price_egp":6_500_000,"price_per_sqm":46_429,
     "delivery_year":2026,"payment_years":8,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Security","developer":"Sodic"},

    {"unit_id":"NC004","zone":"New Cairo","compound":"Hyde Park","type":"3BR",
     "area_sqm":195,"bedrooms":3,"bathrooms":3,"floor":7,"total_floors":10,
     "view":"Garden View","price_egp":9_200_000,"price_per_sqm":47_179,
     "delivery_year":2026,"payment_years":10,"down_payment_pct":15,
     "finishing":"Fully-finished","amenities":"Pool,Gym,Club,School,Security","developer":"Hyde Park"},

    {"unit_id":"NC005","zone":"New Cairo","compound":"Mountain View iCity","type":"Townhouse",
     "area_sqm":240,"bedrooms":4,"bathrooms":3,"floor":0,"total_floors":3,
     "view":"Park View","price_egp":13_500_000,"price_per_sqm":56_250,
     "delivery_year":2025,"payment_years":9,"down_payment_pct":20,
     "finishing":"Core & Shell","amenities":"Pool,Gym,Club,Security","developer":"Mountain View"},

    {"unit_id":"NC006","zone":"New Cairo","compound":"Palm Hills New Cairo","type":"Villa",
     "area_sqm":350,"bedrooms":5,"bathrooms":4,"floor":0,"total_floors":2,
     "view":"Park View","price_egp":22_000_000,"price_per_sqm":62_857,
     "delivery_year":2027,"payment_years":10,"down_payment_pct":20,
     "finishing":"Core & Shell","amenities":"Private Pool,Gym,Club,School,Security","developer":"Palm Hills"},

    {"unit_id":"NC007","zone":"New Cairo","compound":"Mivida","type":"2BR",
     "area_sqm":155,"bedrooms":2,"bathrooms":2,"floor":4,"total_floors":9,
     "view":"Garden View","price_egp":7_800_000,"price_per_sqm":50_323,
     "delivery_year":2026,"payment_years":8,"down_payment_pct":15,
     "finishing":"Fully-finished","amenities":"Pool,Gym,Security,Retail","developer":"Emaar Misr"},

    {"unit_id":"NC008","zone":"New Cairo","compound":"Mivida","type":"3BR",
     "area_sqm":210,"bedrooms":3,"bathrooms":3,"floor":6,"total_floors":9,
     "view":"City View","price_egp":10_500_000,"price_per_sqm":50_000,
     "delivery_year":2026,"payment_years":9,"down_payment_pct":15,
     "finishing":"Fully-finished","amenities":"Pool,Gym,Security,Retail","developer":"Emaar Misr"},

    # ── North Coast ────────────────────────────────────────────────────────
    {"unit_id":"NCA001","zone":"North Coast","compound":"Hacienda Bay","type":"Chalet",
     "area_sqm":85,"bedrooms":1,"bathrooms":1,"floor":0,"total_floors":2,
     "view":"Sea View","price_egp":5_500_000,"price_per_sqm":64_706,
     "delivery_year":2025,"payment_years":5,"down_payment_pct":25,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Club,Security","developer":"Palm Hills"},

    {"unit_id":"NCA002","zone":"North Coast","compound":"Hacienda Bay","type":"Chalet",
     "area_sqm":130,"bedrooms":2,"bathrooms":2,"floor":0,"total_floors":2,
     "view":"Sea View","price_egp":9_200_000,"price_per_sqm":70_769,
     "delivery_year":2025,"payment_years":6,"down_payment_pct":25,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Club,Security","developer":"Palm Hills"},

    {"unit_id":"NCA003","zone":"North Coast","compound":"Marassi","type":"Studio",
     "area_sqm":52,"bedrooms":0,"bathrooms":1,"floor":1,"total_floors":4,
     "view":"Sea View","price_egp":4_100_000,"price_per_sqm":78_846,
     "delivery_year":2025,"payment_years":5,"down_payment_pct":20,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Marina,Security","developer":"Emaar Misr"},

    {"unit_id":"NCA004","zone":"North Coast","compound":"Marassi","type":"2BR",
     "area_sqm":145,"bedrooms":2,"bathrooms":2,"floor":2,"total_floors":4,
     "view":"Sea View","price_egp":13_000_000,"price_per_sqm":89_655,
     "delivery_year":2026,"payment_years":7,"down_payment_pct":20,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Marina,Hotel,Security","developer":"Emaar Misr"},

    {"unit_id":"NCA005","zone":"North Coast","compound":"Marassi","type":"Villa",
     "area_sqm":400,"bedrooms":5,"bathrooms":5,"floor":0,"total_floors":2,
     "view":"Sea View","price_egp":45_000_000,"price_per_sqm":112_500,
     "delivery_year":2027,"payment_years":8,"down_payment_pct":30,
     "finishing":"Fully-finished","amenities":"Private Pool,Beach,Club,Security","developer":"Emaar Misr"},

    {"unit_id":"NCA006","zone":"North Coast","compound":"Sidi Heneish","type":"Chalet",
     "area_sqm":70,"bedrooms":1,"bathrooms":1,"floor":0,"total_floors":3,
     "view":"Garden View","price_egp":2_800_000,"price_per_sqm":40_000,
     "delivery_year":2025,"payment_years":5,"down_payment_pct":15,
     "finishing":"Semi-finished","amenities":"Pool,Security","developer":"Local Developer"},

    {"unit_id":"NCA007","zone":"North Coast","compound":"La Vista Ray","type":"Chalet",
     "area_sqm":110,"bedrooms":2,"bathrooms":2,"floor":1,"total_floors":3,
     "view":"Sea View","price_egp":7_500_000,"price_per_sqm":68_182,
     "delivery_year":2026,"payment_years":6,"down_payment_pct":20,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Club,Security","developer":"La Vista"},

    {"unit_id":"NCA008","zone":"North Coast","compound":"Fouka Bay","type":"Studio",
     "area_sqm":48,"bedrooms":0,"bathrooms":1,"floor":2,"total_floors":5,
     "view":"Sea View","price_egp":3_800_000,"price_per_sqm":79_167,
     "delivery_year":2026,"payment_years":6,"down_payment_pct":20,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Security","developer":"Mountain View"},

    {"unit_id":"NCA009","zone":"North Coast","compound":"Fouka Bay","type":"3BR",
     "area_sqm":220,"bedrooms":3,"bathrooms":3,"floor":0,"total_floors":2,
     "view":"Sea View","price_egp":19_500_000,"price_per_sqm":88_636,
     "delivery_year":2027,"payment_years":8,"down_payment_pct":25,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Club,Security","developer":"Mountain View"},

    # ── Sheikh Zayed ───────────────────────────────────────────────────────
    {"unit_id":"SZ001","zone":"Sheikh Zayed","compound":"Sodic West","type":"1BR",
     "area_sqm":85,"bedrooms":1,"bathrooms":1,"floor":3,"total_floors":8,
     "view":"Garden View","price_egp":3_200_000,"price_per_sqm":37_647,
     "delivery_year":2025,"payment_years":7,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Security","developer":"Sodic"},

    {"unit_id":"SZ002","zone":"Sheikh Zayed","compound":"Sodic West","type":"2BR",
     "area_sqm":135,"bedrooms":2,"bathrooms":2,"floor":5,"total_floors":8,
     "view":"City View","price_egp":5_800_000,"price_per_sqm":42_963,
     "delivery_year":2026,"payment_years":8,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Security","developer":"Sodic"},

    {"unit_id":"SZ003","zone":"Sheikh Zayed","compound":"Palm Hills October","type":"Villa",
     "area_sqm":320,"bedrooms":4,"bathrooms":4,"floor":0,"total_floors":2,
     "view":"Park View","price_egp":18_000_000,"price_per_sqm":56_250,
     "delivery_year":2026,"payment_years":10,"down_payment_pct":20,
     "finishing":"Core & Shell","amenities":"Private Pool,Club,School,Security","developer":"Palm Hills"},

    {"unit_id":"SZ004","zone":"Sheikh Zayed","compound":"Westown","type":"3BR",
     "area_sqm":190,"bedrooms":3,"bathrooms":3,"floor":4,"total_floors":10,
     "view":"Garden View","price_egp":8_400_000,"price_per_sqm":44_211,
     "delivery_year":2025,"payment_years":8,"down_payment_pct":15,
     "finishing":"Fully-finished","amenities":"Pool,Gym,Security,Retail","developer":"Sodic"},

    {"unit_id":"SZ005","zone":"Sheikh Zayed","compound":"Allegria","type":"Townhouse",
     "area_sqm":260,"bedrooms":4,"bathrooms":3,"floor":0,"total_floors":3,
     "view":"Golf View","price_egp":15_500_000,"price_per_sqm":59_615,
     "delivery_year":2025,"payment_years":9,"down_payment_pct":20,
     "finishing":"Core & Shell","amenities":"Golf,Pool,Club,Security","developer":"Sodic"},

    # ── Maadi ──────────────────────────────────────────────────────────────
    {"unit_id":"M001","zone":"Maadi","compound":"Standalone","type":"1BR",
     "area_sqm":80,"bedrooms":1,"bathrooms":1,"floor":2,"total_floors":6,
     "view":"Street View","price_egp":2_400_000,"price_per_sqm":30_000,
     "delivery_year":2024,"payment_years":3,"down_payment_pct":30,
     "finishing":"Fully-finished","amenities":"Security","developer":"Private"},

    {"unit_id":"M002","zone":"Maadi","compound":"Standalone","type":"2BR",
     "area_sqm":120,"bedrooms":2,"bathrooms":2,"floor":3,"total_floors":6,
     "view":"Street View","price_egp":3_800_000,"price_per_sqm":31_667,
     "delivery_year":2024,"payment_years":3,"down_payment_pct":30,
     "finishing":"Fully-finished","amenities":"Security","developer":"Private"},

    {"unit_id":"M003","zone":"Maadi","compound":"Maadi Degla","type":"3BR",
     "area_sqm":175,"bedrooms":3,"bathrooms":2,"floor":4,"total_floors":8,
     "view":"Nile View","price_egp":8_500_000,"price_per_sqm":48_571,
     "delivery_year":2025,"payment_years":5,"down_payment_pct":25,
     "finishing":"Fully-finished","amenities":"Pool,Security,Concierge","developer":"Private"},

    # ── Heliopolis ─────────────────────────────────────────────────────────
    {"unit_id":"H001","zone":"Heliopolis","compound":"Standalone","type":"2BR",
     "area_sqm":115,"bedrooms":2,"bathrooms":2,"floor":1,"total_floors":5,
     "view":"Street View","price_egp":3_200_000,"price_per_sqm":27_826,
     "delivery_year":2024,"payment_years":2,"down_payment_pct":40,
     "finishing":"Fully-finished","amenities":"Security","developer":"Private"},

    {"unit_id":"H002","zone":"Heliopolis","compound":"Standalone","type":"3BR",
     "area_sqm":160,"bedrooms":3,"bathrooms":2,"floor":3,"total_floors":7,
     "view":"Street View","price_egp":4_800_000,"price_per_sqm":30_000,
     "delivery_year":2024,"payment_years":3,"down_payment_pct":35,
     "finishing":"Semi-finished","amenities":"Security","developer":"Private"},

    {"unit_id":"H003","zone":"Heliopolis","compound":"Bayt Al Watan","type":"1BR",
     "area_sqm":78,"bedrooms":1,"bathrooms":1,"floor":2,"total_floors":6,
     "view":"Garden View","price_egp":2_100_000,"price_per_sqm":26_923,
     "delivery_year":2025,"payment_years":6,"down_payment_pct":20,
     "finishing":"Semi-finished","amenities":"Pool,Security","developer":"Talaat Moustafa"},

    # ── 6th of October City ────────────────────────────────────────────────
    {"unit_id":"OC001","zone":"6th October","compound":"Zayed City","type":"Studio",
     "area_sqm":50,"bedrooms":0,"bathrooms":1,"floor":4,"total_floors":10,
     "view":"City View","price_egp":1_250_000,"price_per_sqm":25_000,
     "delivery_year":2025,"payment_years":7,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Gym,Security","developer":"Talaat Moustafa"},

    {"unit_id":"OC002","zone":"6th October","compound":"Zayed City","type":"2BR",
     "area_sqm":130,"bedrooms":2,"bathrooms":2,"floor":6,"total_floors":10,
     "view":"City View","price_egp":3_400_000,"price_per_sqm":26_154,
     "delivery_year":2025,"payment_years":7,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Security","developer":"Talaat Moustafa"},

    {"unit_id":"OC003","zone":"6th October","compound":"Swan Lake","type":"Townhouse",
     "area_sqm":230,"bedrooms":3,"bathrooms":3,"floor":0,"total_floors":3,
     "view":"Park View","price_egp":9_500_000,"price_per_sqm":41_304,
     "delivery_year":2026,"payment_years":9,"down_payment_pct":15,
     "finishing":"Core & Shell","amenities":"Pool,Club,Security","developer":"Hassan Allam"},

    # ── Additional New Cairo (diversity) ───────────────────────────────────
    {"unit_id":"NC009","zone":"New Cairo","compound":"Katameya Heights","type":"Penthouse",
     "area_sqm":280,"bedrooms":3,"bathrooms":3,"floor":12,"total_floors":12,
     "view":"City View","price_egp":16_000_000,"price_per_sqm":57_143,
     "delivery_year":2025,"payment_years":5,"down_payment_pct":30,
     "finishing":"Fully-finished","amenities":"Private Terrace,Pool,Gym,Security","developer":"Katameya"},

    {"unit_id":"NC010","zone":"New Cairo","compound":"Cairo Festival City","type":"1BR",
     "area_sqm":95,"bedrooms":1,"bathrooms":1,"floor":8,"total_floors":15,
     "view":"Garden View","price_egp":4_500_000,"price_per_sqm":47_368,
     "delivery_year":2026,"payment_years":8,"down_payment_pct":15,
     "finishing":"Fully-finished","amenities":"Pool,Gym,Mall Access,Security","developer":"Al-Futtaim"},

    {"unit_id":"NC011","zone":"New Cairo","compound":"Uptown Cairo","type":"2BR",
     "area_sqm":148,"bedrooms":2,"bathrooms":2,"floor":3,"total_floors":10,
     "view":"Golf View","price_egp":7_200_000,"price_per_sqm":48_649,
     "delivery_year":2025,"payment_years":8,"down_payment_pct":15,
     "finishing":"Semi-finished","amenities":"Golf,Pool,Club,Security","developer":"Emaar Misr"},

    {"unit_id":"NC012","zone":"New Cairo","compound":"Palm Hills New Cairo","type":"Villa",
     "area_sqm":420,"bedrooms":5,"bathrooms":5,"floor":0,"total_floors":2,
     "view":"Park View","price_egp":28_000_000,"price_per_sqm":66_667,
     "delivery_year":2027,"payment_years":10,"down_payment_pct":25,
     "finishing":"Core & Shell","amenities":"Private Pool,Gym,Club,School,Security","developer":"Palm Hills"},

    # ── Additional North Coast ─────────────────────────────────────────────
    {"unit_id":"NCA010","zone":"North Coast","compound":"Hacienda White","type":"Chalet",
     "area_sqm":95,"bedrooms":2,"bathrooms":2,"floor":0,"total_floors":2,
     "view":"Sea View","price_egp":8_200_000,"price_per_sqm":86_316,
     "delivery_year":2025,"payment_years":6,"down_payment_pct":25,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Club,Security","developer":"Palm Hills"},

    {"unit_id":"NCA011","zone":"North Coast","compound":"Amwaj","type":"Studio",
     "area_sqm":45,"bedrooms":0,"bathrooms":1,"floor":1,"total_floors":4,
     "view":"Sea View","price_egp":3_200_000,"price_per_sqm":71_111,
     "delivery_year":2026,"payment_years":5,"down_payment_pct":20,
     "finishing":"Fully-finished","amenities":"Beach,Pool,Security","developer":"Tatweer Misr"},

    {"unit_id":"NCA012","zone":"North Coast","compound":"D-Bay","type":"2BR",
     "area_sqm":138,"bedrooms":2,"bathrooms":2,"floor":0,"total_floors":3,
     "view":"Garden View","price_egp":6_500_000,"price_per_sqm":47_101,
     "delivery_year":2026,"payment_years":7,"down_payment_pct":20,
     "finishing":"Semi-finished","amenities":"Pool,Club,Security","developer":"Ora"},

    # ── Administrative Capital (New Capital) ───────────────────────────────
    {"unit_id":"AC001","zone":"New Capital","compound":"Midtown Solo","type":"Studio",
     "area_sqm":58,"bedrooms":0,"bathrooms":1,"floor":5,"total_floors":14,
     "view":"City View","price_egp":1_800_000,"price_per_sqm":31_034,
     "delivery_year":2026,"payment_years":8,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Security","developer":"Saudi Egyptian"},

    {"unit_id":"AC002","zone":"New Capital","compound":"IL Bosco","type":"2BR",
     "area_sqm":148,"bedrooms":2,"bathrooms":2,"floor":3,"total_floors":10,
     "view":"Garden View","price_egp":5_900_000,"price_per_sqm":39_865,
     "delivery_year":2026,"payment_years":8,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Club,Security","developer":"Misr Italia"},

    {"unit_id":"AC003","zone":"New Capital","compound":"IL Bosco","type":"Townhouse",
     "area_sqm":250,"bedrooms":4,"bathrooms":3,"floor":0,"total_floors":3,
     "view":"Park View","price_egp":11_000_000,"price_per_sqm":44_000,
     "delivery_year":2027,"payment_years":9,"down_payment_pct":15,
     "finishing":"Core & Shell","amenities":"Pool,Club,Security","developer":"Misr Italia"},

    {"unit_id":"AC004","zone":"New Capital","compound":"Haptown","type":"1BR",
     "area_sqm":88,"bedrooms":1,"bathrooms":1,"floor":7,"total_floors":18,
     "view":"City View","price_egp":3_100_000,"price_per_sqm":35_227,
     "delivery_year":2027,"payment_years":9,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Security","developer":"Hassan Allam"},

    {"unit_id":"AC005","zone":"New Capital","compound":"Capital Heights","type":"3BR",
     "area_sqm":210,"bedrooms":3,"bathrooms":3,"floor":10,"total_floors":20,
     "view":"City View","price_egp":8_800_000,"price_per_sqm":41_905,
     "delivery_year":2027,"payment_years":10,"down_payment_pct":15,
     "finishing":"Semi-finished","amenities":"Pool,Gym,Club,Security","developer":"Talaat Moustafa"},

    # ── Zamalek / Central Cairo (luxury resale market) ─────────────────────
    {"unit_id":"Z001","zone":"Zamalek","compound":"Standalone","type":"3BR",
     "area_sqm":220,"bedrooms":3,"bathrooms":3,"floor":5,"total_floors":10,
     "view":"Nile View","price_egp":18_000_000,"price_per_sqm":81_818,
     "delivery_year":2024,"payment_years":1,"down_payment_pct":80,
     "finishing":"Fully-finished","amenities":"Doorman,Security","developer":"Private"},

    {"unit_id":"Z002","zone":"Zamalek","compound":"Standalone","type":"2BR",
     "area_sqm":145,"bedrooms":2,"bathrooms":2,"floor":3,"total_floors":8,
     "view":"Nile View","price_egp":11_000_000,"price_per_sqm":75_862,
     "delivery_year":2024,"payment_years":1,"down_payment_pct":80,
     "finishing":"Fully-finished","amenities":"Doorman,Security","developer":"Private"},

    # ── Shorouk / Badr City (affordable) ──────────────────────────────────
    {"unit_id":"S001","zone":"Shorouk","compound":"Bella Vista","type":"Studio",
     "area_sqm":52,"bedrooms":0,"bathrooms":1,"floor":2,"total_floors":8,
     "view":"Garden View","price_egp":1_100_000,"price_per_sqm":21_154,
     "delivery_year":2025,"payment_years":6,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Security","developer":"Local Developer"},

    {"unit_id":"S002","zone":"Shorouk","compound":"Bella Vista","type":"2BR",
     "area_sqm":125,"bedrooms":2,"bathrooms":2,"floor":4,"total_floors":8,
     "view":"City View","price_egp":2_700_000,"price_per_sqm":21_600,
     "delivery_year":2025,"payment_years":6,"down_payment_pct":10,
     "finishing":"Semi-finished","amenities":"Pool,Security","developer":"Local Developer"},

    {"unit_id":"S003","zone":"Shorouk","compound":"Green Valley","type":"1BR",
     "area_sqm":75,"bedrooms":1,"bathrooms":1,"floor":1,"total_floors":6,
     "view":"Garden View","price_egp":1_500_000,"price_per_sqm":20_000,
     "delivery_year":2025,"payment_years":5,"down_payment_pct":15,
     "finishing":"Semi-finished","amenities":"Security","developer":"Local Developer"},
]

def get_dataframe() -> pd.DataFrame:
    df = pd.DataFrame(UNITS)
    # Derived features
    df["monthly_installment_egp"] = (
        df["price_egp"] * (1 - df["down_payment_pct"] / 100)
        / (df["payment_years"] * 12)
    ).round(0)
    df["is_sea_view"] = (df["view"] == "Sea View").astype(int)
    df["is_coastal"] = (df["zone"] == "North Coast").astype(int)
    df["floor_ratio"] = df["floor"] / df["total_floors"].replace(0, 1)
    return df


if __name__ == "__main__":
    df = get_dataframe()
    print(f"Dataset: {len(df)} units across {df['zone'].nunique()} zones")
    print(df.groupby("zone")[["price_per_sqm","area_sqm"]].mean().round(0))
