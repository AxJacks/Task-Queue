"""Task Queue Worker - Polls for tasks and executes them"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import json
import time
from datetime import datetime
import config
from src.tasks import TASK_REGISTRY


class Worker:
    """Worker process that executes tasks from the queue"""
    
    def __init__(self, worker_id, db_path=None):
        self.worker_id = worker_id
        self.db_path = db_path or config.DB_PATH
        self.running = True
        print(f"Worker {self.worker_id} started")
    
    def heartbeat(self):
        """Send heartbeat to indicate worker is alive"""
        db = sqlite3.connect(self.db_path)
        db.execute("""
            INSERT OR REPLACE INTO workers (worker_id, last_heartbeat, status)
            VALUES (?, ?, 'active')
        """, (self.worker_id, datetime.now()))
        db.commit()
        db.close()
    
    def get_next_task(self):
        """Poll for the next available task"""
        db = sqlite3.connect(self.db_path)
        db.execute("BEGIN IMMEDIATE")
        
        cursor = db.execute("""
            SELECT task_id, payload, retry_count, max_retries
            FROM tasks
            WHERE status = 'pending'
            ORDER BY priority DESC, created_at ASC
            LIMIT 1
        """)
        
        task = cursor.fetchone()
        
        if task:
            db.execute("""
                UPDATE tasks 
                SET status = 'in_progress', started_at = ?
                WHERE task_id = ?
            """, (datetime.now(), task[0]))
            db.commit()
        else:
            db.rollback()
        
        db.close()
        return task
    
    def execute_task(self, task_id, payload, retry_count, max_retries):
        """Execute a task"""
        try:
            data = json.loads(payload)
            func_name = data['func']
            args = data['args']
            
            if func_name not in TASK_REGISTRY:
                raise ValueError(f"Unknown task function: {func_name}")
            
            task_func = TASK_REGISTRY[func_name]
            
            print(f"[{self.worker_id}] Executing {func_name}")
            result = task_func(**args)
            
            db = sqlite3.connect(self.db_path)
            db.execute("""
                UPDATE tasks 
                SET status = 'completed', completed_at = ?
                WHERE task_id = ?
            """, (datetime.now(), task_id))
            db.commit()
            db.close()
            
            print(f"[{self.worker_id}] Completed: {func_name}")
            
        except Exception as e:
            print(f"[{self.worker_id}] Failed: {str(e)}")
            self.handle_failure(task_id, payload, retry_count, max_retries, str(e))
    
    def handle_failure(self, task_id, payload, retry_count, max_retries, error):
        """Handle task failure with retry logic"""
        db = sqlite3.connect(self.db_path)
        
        if retry_count < max_retries:
            backoff = config.INITIAL_BACKOFF * (config.BACKOFF_MULTIPLIER ** retry_count)
            print(f"[{self.worker_id}] Retrying in {backoff}s (attempt {retry_count + 1}/{max_retries})")
            time.sleep(backoff)
            
            db.execute("""
                UPDATE tasks 
                SET status = 'pending', retry_count = retry_count + 1
                WHERE task_id = ?
            """, (task_id,))
        else:
            print(f"[{self.worker_id}] Moved to DLQ after {max_retries} retries")
            
            db.execute("""
                INSERT INTO dead_letter_queue (task_id, payload, failure_reason, failed_at)
                VALUES (?, ?, ?, ?)
            """, (task_id, payload, error, datetime.now()))
            
            db.execute("""
                UPDATE tasks 
                SET status = 'failed'
                WHERE task_id = ?
            """, (task_id,))
        
        db.commit()
        db.close()
    
    def run(self):
        """Main worker loop"""
        last_heartbeat = time.time()
        
        while self.running:
            if time.time() - last_heartbeat >= config.HEARTBEAT_INTERVAL:
                self.heartbeat()
                last_heartbeat = time.time()
            
            task = self.get_next_task()
            if task:
                task_id, payload, retry_count, max_retries = task
                self.execute_task(task_id, payload, retry_count, max_retries)
            else:
                time.sleep(config.POLL_INTERVAL)


def start_worker(worker_id):
    """Entry point for starting a worker process"""
    worker = Worker(worker_id)
    try:
        worker.run()
    except KeyboardInterrupt:
        print(f"\nWorker {worker_id} stopped")
