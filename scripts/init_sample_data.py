import argparse
import json
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


DOUYIN_DATA = [
    {
        "date": "2025-10-20",
        "channel_id": "douyin_live_001",
        "sku_id": "sku_cat_001",
        "campaign_type": "Influencer Live Stream",
        "influencer_name": "Cute Pet Qiang",
        "gmv": 1428857.86,
        "order_count": 23814,
        "cost_structure": {
            "ad_traffic_fee": 428657.36,
            "commission_rate": 0.2,
            "tech_service_fee": 0.05,
        },
        "after_sales": {
            "return_order_count": 7144,
            "refund_amount": 428657.36,
            "top_return_reason": "Damaged Packaging",
        },
    },
    {
        "date": "2025-10-20",
        "channel_id": "douyin_store",
        "sku_id": "sku_cat_002",
        "campaign_type": "Store Direct",
        "influencer_name": "N/A",
        "gmv": 827.17,
        "order_count": 20,
        "cost_structure": {
            "ad_traffic_fee": 82.72,
            "commission_rate": 0.05,
            "tech_service_fee": 0.05,
        },
        "after_sales": {
            "return_order_count": 1,
            "refund_amount": 41.36,
            "top_return_reason": "7 Days Return No Reason",
        },
    },
    {
        "date": "2025-10-20",
        "channel_id": "douyin_short_video",
        "sku_id": "sku_toy_003",
        "campaign_type": "Short Video Ads",
        "influencer_name": "Pet Lab",
        "gmv": 1054.74,
        "order_count": 26,
        "cost_structure": {
            "ad_traffic_fee": 105.47,
            "commission_rate": 0.08,
            "tech_service_fee": 0.05,
        },
        "after_sales": {
            "return_order_count": 2,
            "refund_amount": 84.38,
            "top_return_reason": "Changed Mind",
        },
    },
]


TMALL_DATA = [
    {
        "date": "2025-10-20",
        "channel_id": "tmall_flagship",
        "sku_id": "sku_cat_001",
        "gmv": 32597.36,
        "marketing_fee": 3259.74,
        "platform_commission": 0.05,
        "refund_amount": 651.95,
        "order_status": "settled",
    },
    {
        "date": "2025-10-20",
        "channel_id": "tmall_flagship",
        "sku_id": "sku_cat_002",
        "gmv": 556.30,
        "marketing_fee": 27.81,
        "platform_commission": 0.05,
        "refund_amount": 0.0,
        "order_status": "settled",
    },
    {
        "date": "2025-10-20",
        "channel_id": "tmall_flagship",
        "sku_id": "sku_toy_003",
        "gmv": 459.76,
        "marketing_fee": 22.99,
        "platform_commission": 0.05,
        "refund_amount": 0.0,
        "order_status": "settled",
    },
]


ERP_ROWS = [
    ("sku_cat_001", "Deep Sea Fish Oil Cat Food - Classic", 35.0, 5.0, 50000),
    ("sku_cat_002", "Tofu Cat Litter", 12.0, 8.0, 20000),
    ("sku_toy_003", "Interactive Cat Toy", 15.0, 3.0, 10000),
]


def write_json(path: Path, payload: list[dict], force: bool) -> None:
    if path.exists() and not force:
        print(f"skip existing {path}")
        return

    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {path}")


def write_erp(path: Path, force: bool) -> None:
    if path.exists() and not force:
        print(f"skip existing {path}")
        return

    if path.exists():
        path.unlink()

    conn = sqlite3.connect(path)
    try:
        conn.execute(
            """
            CREATE TABLE product_costs (
                sku_id TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                production_cost REAL NOT NULL,
                logistics_cost REAL NOT NULL,
                warehouse_stock INTEGER NOT NULL
            )
            """
        )
        conn.executemany(
            """
            INSERT INTO product_costs (
                sku_id,
                product_name,
                production_cost,
                logistics_cost,
                warehouse_stock
            ) VALUES (?, ?, ?, ?, ?)
            """,
            ERP_ROWS,
        )
        conn.commit()
    finally:
        conn.close()

    print(f"wrote {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create sample data for FinMatrix.")
    parser.add_argument("--force", action="store_true", help="overwrite existing data files")
    args = parser.parse_args()

    DATA_DIR.mkdir(exist_ok=True)
    write_json(DATA_DIR / "douyin_data.json", DOUYIN_DATA, args.force)
    write_json(DATA_DIR / "tmall_data.json", TMALL_DATA, args.force)
    write_erp(DATA_DIR / "erp.db", args.force)


if __name__ == "__main__":
    main()
