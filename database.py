import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    
    # Main stats table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            queries_total INTEGER,
            ipv4_queries INTEGER,
            ipv6_queries INTEGER,
            responses_sent INTEGER,
            cache_hits INTEGER,
            cache_misses INTEGER,
            query_A INTEGER,
            query_AAAA INTEGER,
            query_MX INTEGER,
            query_CNAME INTEGER,
            query_TXT INTEGER,
            query_PTR INTEGER,
            query_NS INTEGER,
            query_SOA INTEGER
        )
    """)
    
    # Top domains table (initialized in top_domains.py)
    
    conn.commit()
    conn.close()

def save_stats(stats):
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO stats (
            queries_total, ipv4_queries, ipv6_queries, responses_sent,
            cache_hits, cache_misses, query_A, query_AAAA, query_MX,
            query_CNAME, query_TXT, query_PTR, query_NS, query_SOA
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        stats.get('queries.total', 0),
        stats.get('queries.ipv4', 0),
        stats.get('queries.ipv6', 0),
        stats.get('responses.sent', 0),
        stats.get('cache.hits', 0),
        stats.get('cache.misses', 0),
        stats.get('query.A', 0),
        stats.get('query.AAAA', 0),
        stats.get('query.MX', 0),
        stats.get('query.CNAME', 0),
        stats.get('query.TXT', 0),
        stats.get('query.PTR', 0),
        stats.get('query.NS', 0),
        stats.get('query.SOA', 0)
    ))
    
    conn.commit()
    conn.close()

def get_recent_stats(limit=20):
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    
    cur.execute(f"""
        SELECT * FROM stats 
        ORDER BY timestamp DESC 
        LIMIT {limit}
    """)
    
    rows = cur.fetchall()
    conn.close()
    
    return rows

def get_last_stat():
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    
    cur.execute("""
        SELECT * FROM stats 
        ORDER BY timestamp DESC 
        LIMIT 1
    """)
    
    row = cur.fetchone()
    conn.close()
    
    return row