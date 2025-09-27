from flask import Flask, render_template, jsonify
import json
from datetime import datetime
import threading
import time

from bind_collector import get_bind_stats
from database import init_db, save_stats, get_recent_stats, get_last_stat
from top_domains import get_top_domains

app = Flask(__name__)

# Initialize database
init_db()

def background_collector():
    """Collect stats every minute in background"""
    while True:
        try:
            stats = get_bind_stats()
            if stats:
                save_stats(stats)
                print(f"[{datetime.now()}] Stats collected: {stats.get('queries.total', 0)} queries")
        except Exception as e:
            print(f"Error collecting stats: {e}")
        
        time.sleep(60)  # Collect every 60 seconds

# Start background collector
collector_thread = threading.Thread(target=background_collector, daemon=True)
collector_thread.start()

@app.route('/')
def dashboard():
    return render_template('index.html')

@app.route('/api/current')
def api_current():
    last_stat = get_last_stat()
    if last_stat:
        stat_dict = {
            'timestamp': last_stat[1],
            'queries_total': last_stat[2],
            'ipv4_queries': last_stat[3],
            'ipv6_queries': last_stat[4],
            'responses_sent': last_stat[5],
            'cache_hits': last_stat[6],
            'cache_misses': last_stat[7],
            'query_A': last_stat[8],
            'query_AAAA': last_stat[9],
            'query_MX': last_stat[10],
            'query_CNAME': last_stat[11],
            'query_TXT': last_stat[12],
            'query_PTR': last_stat[13],
            'query_NS': last_stat[14],
            'query_SOA': last_stat[15]
        }
        return jsonify(stat_dict)
    return jsonify({})

@app.route('/api/history')
def api_history():
    recent = get_recent_stats(30)  # Last 30 records
    data = []
    
    for row in reversed(recent):  # Reverse for proper timeline
        data.append({
            'timestamp': row[1][-8:],  # Show only time part
            'queries_total': row[2],
            'ipv4_queries': row[3],
            'ipv6_queries': row[4],
            'responses_sent': row[5],
            'cache_hits': row[6],
            'cache_misses': row[7]
        })
    
    return jsonify(data)

@app.route('/api/type-stats')
def api_type_stats():
    last_stat = get_last_stat()
    if last_stat:
        type_data = [
            {'type': 'A', 'count': last_stat[8]},
            {'type': 'AAAA', 'count': last_stat[9]},
            {'type': 'MX', 'count': last_stat[10]},
            {'type': 'CNAME', 'count': last_stat[11]},
            {'type': 'TXT', 'count': last_stat[12]},
            {'type': 'PTR', 'count': last_stat[13]},
            {'type': 'NS', 'count': last_stat[14]},
            {'type': 'SOA', 'count': last_stat[15]}
        ]
        return jsonify(type_data)
    return jsonify([])

@app.route('/api/top-domains')
def api_top_domains():
    """API endpoint for top domains"""
    top_domains = get_top_domains(10)
    return jsonify(top_domains)

@app.route('/api/manual-collect')
def manual_collect():
    """Force collect current stats"""
    try:
        stats = get_bind_stats()
        if stats:
            save_stats(stats)
            return jsonify({'status': 'success', 'data': stats})
        return jsonify({'status': 'error', 'message': 'No data collected'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)