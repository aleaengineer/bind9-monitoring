import requests
import xml.etree.ElementTree as ET
from top_domains import track_domain, extract_domain_from_query

def parse_bind_xml(xml_content):
    root = ET.fromstring(xml_content)
    stats = {}
    queries = []
    
    # Parse queries to track top domains
    try:
        # Look for query names in the XML
        for query_elem in root.findall('.//qname'):
            query_name = query_elem.text
            if query_name:
                domain = extract_domain_from_query(query_name)
                if domain:
                    track_domain(domain)
                    queries.append(domain)
    except Exception as e:
        print(f"Error parsing queries: {e}")
    
    # Parse view statistics
    for view in root.findall('.//view[@name="_default"]/rdtype'):
        name = view.get('name')
        counter = view.find('counter')
        if counter is not None and counter.text:
            stats[f'query.{name}'] = int(counter.text)
    
    # Parse general counters
    counters = root.findall('.//counter')
    for counter in counters:
        name = counter.get('name')
        if counter.text and counter.text.isdigit():
            stats[name] = int(counter.text)
    
    # Map important metrics
    mapped_stats = {
        'queries.total': stats.get('Queryv4', 0) + stats.get('Queryv6', 0),
        'queries.ipv4': stats.get('Queryv4', 0),
        'queries.ipv6': stats.get('Queryv6', 0),
        'responses.sent': stats.get('Response', 0),
        'cache.hits': stats.get('CacheHits', 0),
        'cache.misses': stats.get('CacheMisses', 0),
        'query.A': stats.get('query.A', 0),
        'query.AAAA': stats.get('query.AAAA', 0),
        'query.MX': stats.get('query.MX', 0),
        'query.CNAME': stats.get('query.CNAME', 0),
        'query.TXT': stats.get('query.TXT', 0),
        'query.PTR': stats.get('query.PTR', 0),
        'query.NS': stats.get('query.NS', 0),
        'query.SOA': stats.get('query.SOA', 0)
    }
    
    # Add sample popular domains for demo/testing
    # In production, this comes from actual BIND logs/queries
    stats['sample_top_domains'] = queries[:10] if queries else []
    
    return mapped_stats

def get_bind_stats():
    try:
        url = "http://127.0.0.1:8053/xml"
        response = requests.get(url, timeout=5)
        return parse_bind_xml(response.content)
    except Exception as e:
        print(f"Error fetching BIND stats: {e}")
        return {}

if __name__ == "__main__":
    stats = get_bind_stats()
    print("BIND Stats:", stats)