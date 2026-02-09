"""Task Queue Monitor - Monitors worker health and displays statistics"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import time
from datetime import datetime, timedelta
import config


class Monitor:
    """Monitor for tracking queue health and statistics"""
    
    def __init__(self, db_path=None, timeout_seconds=None):
        self.db_path = db_path or config.DB_PATH
        self.timeout = timeout_seconds or config.WORKER_TIMEOUT
        print("Monitor started\n")
    
    def check_dead_workers(self):
        """Detect and handle dead workers"""
        db = sqlite3.connect(self.db_path)
        cutoff = datetime.now() - timedelta(seconds=self.timeout)
        
        dead_workers = db.execute("""
            SELECT worker_id FROM workers
            WHERE last_heartbeat < ? AND status = 'active'
        """, (cutoff,)).fetchall()
        
        if dead_workers:
            print(f"Warning: Detected {len(dead_workers)} dead workers")
            
            db.execute("""
                UPDATE workers 
                SET status = 'dead' 
                WHERE last_heartbeat < ? AND status = 'active'
            """, (cutoff,))
            
            reassigned = db.execute("""
                UPDATE tasks 
                SET status = 'pending' 
                WHERE status = 'in_progress' 
                AND started_at < ?
            """, (cutoff,)).rowcount
            
            if reassigned > 0:
                print(f"Reassigned {reassigned} tasks from dead workers")
            
            db.commit()
        
        db.close()
    
    def get_stats(self):
        """Get current queue statistics"""
        db = sqlite3.connect(self.db_path)
        
        task_stats = {}
        cursor = db.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
        for status, count in cursor.fetchall():
            task_stats[status] = count
        
        worker_stats = {}
        cursor = db.execute("SELECT status, COUNT(*) FROM workers GROUP BY status")
        for status, count in cursor.fetchall():
            worker_stats[status] = count
        
        dlq_size = db.execute("SELECT COUNT(*) FROM dead_letter_queue").fetchone()[0]
        
        one_min_ago = datetime.now() - timedelta(minutes=1)
        recent_completed = db.execute("""
            SELECT COUNT(*) FROM tasks
            WHERE status = 'completed' AND completed_at > ?
        """, (one_min_ago,)).fetchone()[0]
        
        db.close()
        
        return {
            'tasks': task_stats,
            'workers': worker_stats,
            'dlq_size': dlq_size,
            'throughput_per_min': recent_completed
        }
    
    def print_stats(self):
        """Print formatted statistics to console"""
        stats = self.get_stats()
        
        print("=" * 50)
        print("QUEUE STATISTICS")
        print("=" * 50)
        
        print("\nTasks:")
        for status in ['pending', 'in_progress', 'completed', 'failed']:
            count = stats['tasks'].get(status, 0)
            print(f"  {status}: {count}")
        
        print("\nWorkers:")
        for status in ['active', 'dead']:
            count = stats['workers'].get(status, 0)
            print(f"  {status}: {count}")
        
        print(f"\nDead Letter Queue: {stats['dlq_size']}")
        print(f"Throughput: {stats['throughput_per_min']} tasks/min")
        print()
    
    def run(self):
        """Main monitor loop"""
        try:
            while True:
                self.check_dead_workers()
                self.print_stats()
                time.sleep(config.STATS_REFRESH)
        except KeyboardInterrupt:
            print("\nMonitor stopped")


if __name__ == '__main__':
    monitor = Monitor()
    monitor.run()
