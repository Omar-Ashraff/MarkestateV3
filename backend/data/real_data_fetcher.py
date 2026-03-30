"""
data/real_data_fetcher.py
──────────────────────────
Real Data Fetcher — 3 sources, one unified output

SOURCE 1: Kaggle API (automated download, needs credentials)
SOURCE 2: Aqarmap live scraper (run on your own machine)
SOURCE 3: CSV column mapper (works with any Egyptian RE dataset)

All sources output the same schema used by clustering_model.py.

USAGE:
    python data/real_data_fetcher.py --source list
    python data/real_data_fetcher.py --source kaggle --dataset 1
    python data/real_data_fetcher.py --source aqarmap --pages 5
    python data/real_data_fetcher.py --source csv --file my_data.csv
"""

import os, sys, json, time, argparse
import pandas as pd
import numpy as np
import requests
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

OUTPUT_DIR = Path(__file__).parent
RAW_DIR    = OUTPUT_DIR / "raw"
RAW_DIR.mkdir(exist_ok=True)


# ══════════════════════════════════════════════════════════════════
# KNOWN KAGGLE DATASETS
# ══════════════════════════════════════════════════════════════════

KAGGLE_DATASETS = [
    {
        "slug": "hassankhaled21/egyptian-real-estate-listings",
        "description": "Egyptian residential properties — comprehensive Aqarmap scrape",
        "url": "https://www.kaggle.com/datasets/hassankhaled21/egyptian-real-estate-listings",
    },
    {
        "slug": "iyadelwy/egypt-housing-prices",
        "description": "Egypt Cairo housing prices — OLX listings, ~3,000 rows",
        "url": "https://www.kaggle.com/datasets/iyadelwy/egypt-housing-prices",
    },
    {
        "slug": "mohammedaltet/egypt-houses-price",
        "description": "Egypt houses from OLX.com — individual seller listings",
        "url": "https://www.kaggle.com/datasets/mohammedaltet/egypt-houses-price",
    },
    {
        "slug": "abdelwahabkamal/egypt-housing-prices",
        "description": "Egypt housing prices — mixed sources",
        "url": "https://www.kaggle.com/datasets/abdelwahabkamal/egypt-housing-prices",
    },
    {
        "slug": "mohammedaltet/egypt-property-prices",
        "description": "Egypt property prices — mixed sources",
        "url": "https://www.kaggle.com/datasets/mohammedaltet/egypt-property-prices",
    },
    {
        "slug": "mu6tf2/egypt-housing-rent",
        "description": "Egypt housing rent data",
        "url": "https://www.kaggle.com/datasets/mu6tf2/egypt-housing-rent",
    },
]


def list_kaggle_datasets():
    print("\n📦 Available Egyptian Real Estate Datasets on Kaggle")
    print("=" * 65)
    for i, ds in enumerate(KAGGLE_DATASETS):
        print(f"\n  [{i}] {ds['slug']}")
        print(f"       {ds['description']}")
        print(f"       {ds['url']}")
    print("\nTo download:")
    print("  1. pip install kaggle")
    print("  2. Add KAGGLE_USERNAME and KAGGLE_KEY to .env")
    print("     (get key from https://www.kaggle.com/settings/account)")
    print("  3. python data/real_data_fetcher.py --source kaggle --dataset 0")


def download_from_kaggle(dataset_index: int = 0) -> Path | None:
    try:
        import kaggle
    except ImportError:
        print("  kaggle not installed. Run: pip install kaggle")
        return None

    username = os.getenv("KAGGLE_USERNAME")
    key      = os.getenv("KAGGLE_KEY")
    if not username or not key:
        print("  Set KAGGLE_USERNAME and KAGGLE_KEY in .env")
        return None

    ds = KAGGLE_DATASETS[dataset_index]
    out_path = RAW_DIR / ds["slug"].replace("/", "_")
    out_path.mkdir(parents=True, exist_ok=True)

    print(f"  Downloading: {ds['slug']}")
    try:
        kaggle.api.authenticate()
        kaggle.api.dataset_download_files(ds["slug"], path=str(out_path), unzip=True)
        print(f"  Downloaded to {out_path}")
        return out_path
    except Exception as e:
        print(f"  Download failed: {e}")
        return None


# ══════════════════════════════════════════════════════════════════
# AQARMAP SCRAPER
# ══════════════════════════════════════════════════════════════════

AQARMAP_BASE = "https://aqarmap.com.eg/en/listing/?listing_type=2&location=1"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

ZONE_MAP = {
    "new cairo": "New Cairo", "fifth settlement": "New Cairo",
    "north coast": "North Coast", "sahel": "North Coast",
    "sheikh zayed": "Sheikh Zayed", "zayed": "Sheikh Zayed",
    "maadi": "Maadi", "heliopolis": "Heliopolis",
    "new capital": "New Capital", "administrative capital": "New Capital",
    "6th october": "6th October", "october": "6th October",
    "zamalek": "Zamalek", "shorouk": "Shorouk",
    "nasr city": "Nasr City", "dokki": "Dokki",
    "mohandessin": "Mohandessin",
}


def _map_zone(raw: str) -> str:
    low = str(raw).lower()
    for k, v in ZONE_MAP.items():
        if k in low:
            return v
    return str(raw).title()


def _parse_price(text: str) -> float:
    import re
    nums = re.sub(r"[^\d.]", "", str(text).replace(",", ""))
    try:
        v = float(nums)
        if v < 1000: v *= 1_000_000
        return v if v > 100_000 else 0
    except ValueError:
        return 0


def _parse_number(text: str) -> float:
    import re
    nums = re.findall(r"\d+\.?\d*", str(text))
    return float(nums[0]) if nums else 0


def _infer_type(title: str, beds) -> str:
    t = str(title).lower()
    if "villa" in t: return "Villa"
    if "townhouse" in t: return "Townhouse"
    if "chalet" in t: return "Chalet"
    if "penthouse" in t: return "Penthouse"
    if "studio" in t or beds == 0: return "Studio"
    return f"{int(beds)}BR"


def scrape_aqarmap(max_pages: int = 5, delay: float = 1.5) -> pd.DataFrame:
    from bs4 import BeautifulSoup
    print(f"\nScraping Aqarmap.com.eg ({max_pages} pages)...")
    rows = []

    for page in range(1, max_pages + 1):
        url = f"{AQARMAP_BASE}&page={page}"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                print(f"  Page {page}: status {resp.status_code}")
                continue
        except Exception as e:
            print(f"  Page {page}: {e}")
            continue

        soup = BeautifulSoup(resp.text, "html.parser")
        cards = (
            soup.find_all("div", class_="listing-card") or
            soup.find_all("div", {"data-testid": "listing-card"}) or
            soup.find_all("article", class_=lambda c: c and "listing" in str(c).lower())
        )

        for i, card in enumerate(cards, len(rows) + 1):
            try:
                price_el = card.find(class_=lambda c: c and "price" in str(c).lower())
                price    = _parse_price(price_el.get_text() if price_el else "")
                if not price: continue

                area_el  = card.find(class_=lambda c: c and "area" in str(c).lower())
                area     = _parse_number(area_el.get_text() if area_el else "") or 100.0
                bed_el   = card.find(class_=lambda c: c and "bed" in str(c).lower())
                beds     = _parse_number(bed_el.get_text() if bed_el else "")
                loc_el   = card.find(class_=lambda c: c and "location" in str(c).lower())
                loc      = loc_el.get_text(strip=True) if loc_el else ""
                title_el = card.find(["h2","h3","h4"])
                title    = title_el.get_text(strip=True) if title_el else ""

                rows.append({
                    "unit_id": f"AQ{i:04d}",
                    "zone": _map_zone(loc),
                    "compound": loc,
                    "type": _infer_type(title, beds),
                    "area_sqm": area,
                    "bedrooms": int(beds),
                    "bathrooms": max(1, int(beds)//2),
                    "floor": 0, "total_floors": 10,
                    "view": "City View",
                    "price_egp": price,
                    "price_per_sqm": round(price / area, 0),
                    "delivery_year": 2025,
                    "payment_years": 7,
                    "down_payment_pct": 10,
                    "finishing": "Semi-finished",
                    "amenities": "Security",
                    "developer": "Private",
                })
            except Exception:
                pass

        print(f"  Page {page}/{max_pages}: {len(rows)} total")
        time.sleep(delay)

    if not rows:
        print("  No data scraped (site may require browser JS — try Kaggle source)")
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    _add_derived(df)
    return df


# ══════════════════════════════════════════════════════════════════
# CSV MAPPER  (handles all Kaggle column variants)
# ══════════════════════════════════════════════════════════════════

ALIASES = {
    # price
    "price": "price_egp", "Price": "price_egp", "total_price": "price_egp",
    "price_egp": "price_egp",
    # area
    "area": "area_sqm", "Area": "area_sqm", "size": "area_sqm", "space": "area_sqm",
    "area_sqm": "area_sqm",
    # bedrooms
    "bedrooms": "bedrooms", "Bedrooms": "bedrooms",
    "rooms": "bedrooms",   # aqarmap uses 'rooms'
    # bathrooms
    "bathrooms": "bathrooms", "Bathrooms": "bathrooms", "baths": "bathrooms",
    # zone
    "location": "zone", "Location": "zone",
    "city": "zone", "City": "zone",
    "district": "zone", "area_name": "zone",
    # type
    "type": "type", "Type": "type",
    "property_type": "type", "category": "type",
    # others
    "compound": "compound", "Compound": "compound", "project": "compound",
    "floor": "floor", "Floor": "floor", "level": "floor",
    "total_floors": "total_floors",
    "view": "view", "View": "view",
    "developer": "developer", "Developer": "developer",
    "finishing": "finishing", "Finishing": "finishing",
    "amenities": "amenities", "Amenities": "amenities",
    "delivery_year": "delivery_year",
    "payment_years": "payment_years",
    "down_payment_pct": "down_payment_pct",
}


def _add_derived(df: pd.DataFrame) -> None:
    """Add ML feature columns in-place."""
    df["zone"] = df["zone"].astype(str)
    df["view"] = df["view"].astype(str) if "view" in df.columns else "City View"
    df["floor"]        = pd.to_numeric(df["floor"] if "floor" in df.columns else pd.Series([0]*len(df)), errors="coerce").fillna(0)
    df["total_floors"] = pd.to_numeric(df["total_floors"] if "total_floors" in df.columns else pd.Series([10]*len(df)), errors="coerce").fillna(10)
    df["floor_ratio"]  = df["floor"] / df["total_floors"].replace(0, 10)
    df["bedrooms"]     = pd.to_numeric(df["bedrooms"] if "bedrooms" in df.columns else pd.Series([2]*len(df)), errors="coerce").fillna(2)
    df["payment_years"]     = pd.to_numeric(df["payment_years"] if "payment_years" in df.columns else pd.Series([7]*len(df)), errors="coerce").fillna(7)
    df["down_payment_pct"]  = pd.to_numeric(df["down_payment_pct"] if "down_payment_pct" in df.columns else pd.Series([10]*len(df)), errors="coerce").fillna(10)
    df["is_sea_view"] = df["view"].str.contains("Sea|sea|Beach|beach", na=False).astype(int)
    df["is_coastal"]  = df["zone"].str.contains("North Coast|Sahel|Ain Sokhna", na=False).astype(int)
    df["monthly_installment_egp"] = (
        df["price_egp"] * (1 - df["down_payment_pct"] / 100)
        / (df["payment_years"] * 12)
    ).round(0)


def load_csv(csv_path: str, verbose: bool = True) -> pd.DataFrame:
    """
    Load any Egyptian real estate CSV and map it to our schema.
    Works with all known Kaggle dataset column formats.

    Args:
        csv_path: Path to CSV file
        verbose:  Print progress

    Returns:
        Clean DataFrame ready for clustering
    """
    if verbose:
        print(f"\nLoading: {csv_path}")
    df = pd.read_csv(csv_path, encoding="utf-8")
    if verbose:
        print(f"  Raw: {df.shape[0]} rows, {df.shape[1]} cols")
        print(f"  Columns: {list(df.columns)}")

    # Rename known aliases
    df = df.rename(columns={c: ALIASES[c] for c in df.columns if c in ALIASES})
    df = df.loc[:, ~df.columns.duplicated()]  # city + district both map to zone

    # Type fallback
    if "type" not in df.columns:
        for c in ["property_type", "category", "Type"]:
            if c in df.columns:
                df["type"] = df[c]
                break
    if "type" not in df.columns:
        df["type"] = "Apartment"

    # Zone fallback
    if "zone" not in df.columns:
        df["zone"] = "Unknown"

    # Numeric coercion
    df["price_egp"] = pd.to_numeric(df.get("price_egp", pd.Series([0]*len(df), dtype=float)), errors="coerce").fillna(0)
    df["area_sqm"]  = pd.to_numeric(df.get("area_sqm",  pd.Series([100]*len(df), dtype=float)), errors="coerce").fillna(100)

    # Filter bad prices
    before = len(df)
    df = df[(df["price_egp"] > 100_000) & (df["price_egp"] < 200_000_000)].copy().reset_index(drop=True)
    if verbose:
        print(f"  Kept {len(df)}/{before} rows after price filter (100K–200M EGP)")

    # Derived
    df["price_per_sqm"] = (df["price_egp"] / df["area_sqm"]).round(0)
    df["unit_id"] = [f"CSV{i:04d}" for i in range(1, len(df)+1)]
    if "view" not in df.columns:
        df["view"] = "City View"

    # Fill missing schema columns with defaults
    defaults = {
        "compound": "Standalone", "developer": "Private",
        "finishing": "Semi-finished", "amenities": "Security",
        "bathrooms": 1, "floor": 0, "total_floors": 10,
        "delivery_year": 2025,
    }
    for col, val in defaults.items():
        if col not in df.columns:
            df[col] = val

    _add_derived(df)

    if verbose:
        print(f"  Done: {len(df)} units | {df['zone'].nunique()} zones")
        print(f"  Price: {df['price_egp'].min()/1e6:.1f}M – {df['price_egp'].max()/1e6:.0f}M EGP")

    return df


def load_multiple_csvs(paths: list[str]) -> pd.DataFrame:
    """Load and combine multiple CSVs into one dataset."""
    dfs = []
    for path in paths:
        df = load_csv(path, verbose=True)
        if not df.empty:
            dfs.append(df)
    if not dfs:
        return pd.DataFrame()
    combined = pd.concat(dfs, ignore_index=True)
    combined["unit_id"] = [f"REAL{i:04d}" for i in range(1, len(combined)+1)]
    print(f"\nCombined: {len(combined)} units across {combined['zone'].nunique()} zones")
    return combined


def save(df: pd.DataFrame, name: str = "real_data") -> Path:
    path = OUTPUT_DIR / f"{name}.csv"
    df.to_csv(path, index=False, encoding="utf-8")
    print(f"Saved {len(df)} rows → {path}")
    return path


# ══════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch real Egyptian real estate data")
    parser.add_argument("--source", choices=["kaggle","aqarmap","csv","list"], default="list")
    parser.add_argument("--dataset", type=int, default=0,
                        help="Kaggle dataset index 0-5 (see --source list)")
    parser.add_argument("--file", type=str, default=None,
                        help="CSV file path (for --source csv)")
    parser.add_argument("--pages", type=int, default=5,
                        help="Pages to scrape (for --source aqarmap)")
    args = parser.parse_args()

    if args.source == "list":
        list_kaggle_datasets()

    elif args.source == "kaggle":
        list_kaggle_datasets()
        out_dir = download_from_kaggle(args.dataset)
        if out_dir:
            csvs = list(out_dir.glob("*.csv"))
            if csvs:
                df = load_csv(str(csvs[0]))
                if not df.empty:
                    save(df, "kaggle_data")

    elif args.source == "aqarmap":
        df = scrape_aqarmap(max_pages=args.pages)
        if not df.empty:
            save(df, "aqarmap_data")

    elif args.source == "csv":
        if not args.file:
            print("Provide --file path.csv")
            sys.exit(1)
        df = load_csv(args.file)
        if not df.empty:
            save(df, Path(args.file).stem + "_clean")
