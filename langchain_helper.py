"""
Minimal, torch-free helper that generates SQL from simple patterns.

This replaces the previous langchain/langchain_google_genai-based
implementation to avoid importing packages that pull in torch on
Windows (which caused WinError 1114). The returned object implements
.run(question) and returns a string containing a SQL query prefixed
with 'SQL: '. main.py extracts the SQL and executes it.
"""
import re
import logging
from urllib.parse import quote_plus
from sqlalchemy import create_engine
from sqlalchemy import text

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def get_db_engine():
    db_user = "root"
    db_password = quote_plus("Pranav@27")
    db_host = "localhost"
    db_name = "atliq_tshirts"
    connection_string = f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}"
    engine = create_engine(connection_string)
    return engine


def simple_sql_for_question(q: str) -> str:
    """Pattern-based SQL generation for common question types.

    Returns a SQL SELECT statement ending with a semicolon.
    """
    ql = q.strip().lower()
    # Known table name
    tbl = "t_shirts"

    # top N most expensive
    m = re.search(r"top\s*(\d+)\s*(most expensive|expensive|price)", ql)
    if m:
        n = int(m.group(1))
        return f"SELECT * FROM {tbl} ORDER BY price DESC LIMIT {n};"

    # top N by stock
    m = re.search(r"top\s*(\d+)\s*(by stock|most in stock|most stock)", ql)
    if m:
        n = int(m.group(1))
        return f"SELECT * FROM {tbl} ORDER BY stock DESC LIMIT {n};"

    # how many in size X
    m = re.search(r"how many.*size\s*([a-z0-9]+)", ql)
    if m:
        size = m.group(1).upper()
        return f"SELECT COUNT(*) AS count FROM {tbl} WHERE size = '{size}';"

    # size and color combined e.g., "How many red t-shirts in size L"
    m = re.search(r"how many.*([a-z]+).*size\s*([a-z0-9]+)", ql)
    if m:
        color = m.group(1)
        size = m.group(2).upper()
        return f"SELECT COUNT(*) AS count FROM {tbl} WHERE color LIKE '%{color}%' AND size = '{size}';"

    # average price of BRAND
    m = re.search(r"average price of\s+([a-z0-9\s\-]+)", ql)
    if m:
        brand = m.group(1).strip().title()
        return f"SELECT AVG(price) AS avg_price FROM {tbl} WHERE brand LIKE '%{brand}%';"

    # show all items for a brand
    m = re.search(r"show (?:me )?all .*\b([a-z0-9\s\-]+)\b.*t-?shirts", ql)
    if m:
        brand = m.group(1).strip().title()
        return f"SELECT * FROM {tbl} WHERE brand LIKE '%{brand}%';"

    # red t-shirts under $25
    m = re.search(r"(red).*under\s*\$?(\d+)", ql)
    if m:
        color = m.group(1)
        price = m.group(2)
        return f"SELECT * FROM {tbl} WHERE color LIKE '%{color}%' AND price < {price};"

    # color filter general e.g., "Show me blue t-shirts"
    m = re.search(r"show me (?:all )?([a-z]+) t-?shirts", ql)
    if m:
        color = m.group(1)
        return f"SELECT * FROM {tbl} WHERE color LIKE '%{color}%';"

    # count by brand
    if "count the number" in ql or "count the number" in ql or re.search(r"count.*by brand", ql):
        return f"SELECT brand, COUNT(*) AS cnt FROM {tbl} GROUP BY brand ORDER BY cnt DESC;"

    # brand with most t-shirts in stock
    if "most t-shirt" in ql or "most t-shirts" in ql or "which brand has the most" in ql:
        return f"SELECT brand, SUM(stock) AS total_stock FROM {tbl} GROUP BY brand ORDER BY total_stock DESC LIMIT 1;"

    # available colors for BRAND
    m = re.search(r"available colors for\s+([a-z0-9\s\-]+)", ql)
    if m:
        brand = m.group(1).strip().title()
        return f"SELECT DISTINCT color FROM {tbl} WHERE brand LIKE '%{brand}%';"

    # total inventory value by brand
    if "total inventory value" in ql or "inventory value by brand" in ql:
        return f"SELECT brand, SUM(price * stock) AS inventory_value FROM {tbl} GROUP BY brand ORDER BY inventory_value DESC;"

    # fallback: return a safe select
    return f"SELECT * FROM {tbl} LIMIT 10;"


def get_few_shot_db_chain():
    """Return a simple extractor object with .run(question) -> str.

    The returned string includes the SQL prefixed by 'SQL: '. main.py will
    extract and execute it.
    """
    engine = get_db_engine()

    class Extractor:
        def __init__(self, engine):
            self.engine = engine

        def run(self, question: str) -> str:
            try:
                sql = simple_sql_for_question(question)
                # Return SQL in a format main.py expects
                return f"SQL: {sql}"
            except Exception as e:
                logger.error(f"Error generating SQL: {e}")
                return f"Error generating SQL: {e}"

    return Extractor(engine)


if __name__ == '__main__':
    ex = get_few_shot_db_chain()
    print(ex.run("Show me the top 5 most expensive t-shirts"))
