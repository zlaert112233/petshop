import sqlite3
import json
import os


# ================= 配置区 =================
TMALL_JSON = r"F:\code\petshop\pet-ecommerce-agent\data\tmall_data.json"
DOUYIN_JSON =r"F:\code\petshop\pet-ecommerce-agent\data\douyin_data.json"
DB_PATH = "F:\code\petshop\pet-ecommerce-agent\data\sales_data.db"  # 输出数据库路径 
# ==========================================

def clean_json_data(filepath):
    """读取 JSON，清理键值空格，并展平嵌套字典"""
    with open(filepath, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
    
    cleaned = []
    for item in raw_data:
        # 1. 清理键和字符串值的首尾空格
        clean_item = {k.strip(): v.strip() if isinstance(v, str) else v for k, v in item.items()}
        
        # 2. 展平嵌套字段 (抖音特有)
        if "cost_structure" in clean_item and isinstance(clean_item["cost_structure"], dict):
            for nk, nv in clean_item["cost_structure"].items():
                clean_item[nk.strip()] = nv
            del clean_item["cost_structure"]
            
        if "after_sales" in clean_item and isinstance(clean_item["after_sales"], dict):
            for nk, nv in clean_item["after_sales"].items():
                clean_item[nk.strip()] = nv
            del clean_item["after_sales"]
            
        cleaned.append(clean_item)
    return cleaned

def setup_db(conn):
    """创建数据表（若不存在）"""
    cursor = conn.cursor()
    
    # 天猫销售表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tmall_sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            channel_id TEXT,
            sku_id TEXT,
            gmv REAL,
            marketing_fee REAL,
            platform_commission REAL,
            refund_amount REAL,
            order_status TEXT
        )
    """)
    
    # 抖音销售表（已展平嵌套字段）
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS douyin_sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            channel_id TEXT,
            sku_id TEXT,
            campaign_type TEXT,
            influencer_name TEXT,
            gmv REAL,
            order_count INTEGER,
            ad_traffic_fee REAL,
            commission_rate REAL,
            tech_service_fee REAL,
            return_order_count INTEGER,
            refund_amount REAL,
            top_return_reason TEXT
        )
    """)
    
    # 创建常用查询索引（大幅提升 Agent 按日期/SKU 查询速度）
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tmall_date_sku ON tmall_sales(date, sku_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_douyin_date_sku ON douyin_sales(date, sku_id)")
    conn.commit()

def batch_insert(conn, table, columns, data):
    """高效批量插入"""
    placeholders = ", ".join(["?"] * len(columns))
    col_names = ", ".join(columns)
    sql = f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})"
    
    # 提取数据行，缺失字段补 None
    rows = [tuple(d.get(col) for col in columns) for d in data]
    conn.executemany(sql, rows)
    conn.commit()
    return len(rows)

if __name__ == "__main__":
    if os.path.exists(DB_PATH):
        print(f"⚠️  已存在 {DB_PATH}，将覆盖重建...")
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    setup_db(conn)
    
    print("📥 开始导入天猫数据...")
    tmall_data = clean_json_data(TMALL_JSON)
    tmall_cols = ["date", "channel_id", "sku_id", "gmv", "marketing_fee", "platform_commission", "refund_amount", "order_status"]
    tmall_cnt = batch_insert(conn, "tmall_sales", tmall_cols, tmall_data)
    print(f"✅ 天猫入库: {tmall_cnt} 条")
    
    print("📥 开始导入抖音数据...")
    douyin_data = clean_json_data(DOUYIN_JSON)
    douyin_cols = ["date", "channel_id", "sku_id", "campaign_type", "influencer_name", "gmv", "order_count", 
                   "ad_traffic_fee", "commission_rate", "tech_service_fee", "return_order_count", "refund_amount", "top_return_reason"]
    douyin_cnt = batch_insert(conn, "douyin_sales", douyin_cols, douyin_data)
    print(f"✅ 抖音入库: {douyin_cnt} 条")
    
    conn.close()
    print(f"🎉 全部完成！数据库已保存至: {os.path.abspath(DB_PATH)}")