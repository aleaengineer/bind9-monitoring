import sqlite3
from collections import defaultdict
import re

def init_top_domains_table():
    """Initialize the top_domains table"""
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS top_domains (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT NOT NULL,
            query_count INTEGER DEFAULT 1,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(domain)
        )
    """)
    
    conn.commit()
    conn.close()

def extract_domain_from_query(query_name):
    """Extract main domain from query (e.g., 'www.tiktok.com' -> 'tiktok.com')"""
    if not query_name or not isinstance(query_name, str):
        return None
    
    # Remove trailing dots
    query_name = query_name.rstrip('.')
    
    # Split by dots
    parts = query_name.split('.')
    
    # Handle common cases
    if len(parts) >= 2:
        # Check for subdomains like www, api, cdn etc.
        if len(parts) >= 3 and len(parts[-1]) <= 3 and len(parts[-2]) <= 3:
            # Handle country codes like co.uk, com.au
            if len(parts) >= 4:
                return '.'.join(parts[-3:])
        elif len(parts) >= 3:
            return '.'.join(parts[-2:])
        else:
            return '.'.join(parts[-2:])
    
    return query_name

def track_domain(domain):
    """Track a domain query in the database"""
    if not domain:
        return
    
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    
    try:
        # Try to update existing record
        cur.execute("""
            UPDATE top_domains 
            SET query_count = query_count + 1, 
                last_seen = CURRENT_TIMESTAMP 
            WHERE domain = ?
        """, (domain,))
        
        # If no rows were affected, insert new record
        if cur.rowcount == 0:
            cur.execute("""
                INSERT OR IGNORE INTO top_domains (domain, query_count) 
                VALUES (?, 1)
            """, (domain,))
        
        conn.commit()
    except Exception as e:
        print(f"Error tracking domain {domain}: {e}")
    finally:
        conn.close()

def get_top_domains(limit=10):
    """Get top domains by query count"""
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    
    cur.execute("""
        SELECT domain, query_count, last_seen 
        FROM top_domains 
        ORDER BY query_count DESC 
        LIMIT ?
    """, (limit,))
    
    results = cur.fetchall()
    conn.close()
    
    return [{'domain': row[0], 'count': row[1], 'last_seen': row[2]} for row in results]

def reset_top_domains():
    """Reset top domains data (for testing purposes)"""
    conn = sqlite3.connect('bind_stats.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM top_domains")
    conn.commit()
    conn.close()

# Initialize the table when module is imported
init_top_domains_table()