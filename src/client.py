"""Task Queue Client - Submit tasks to the queue"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import json
import uuid
from datetime import datetime
import config


class TaskClient:
    """Client for submitting tasks to the queue"""
    
    def __init__(self, db_path=None):
        self.db_path = db_path or config.DB_PATH
        self.db = sqlite3.connect(self.db_path)
    
    def submit_task(self, func_name, args, priority=0, max_retries=None):
        """
        Submit a task to the queue
        
        Args:
            func_name: Name of the task function to execute
            args: Dictionary of arguments to pass to the function
            priority: Task priority (higher = executed first)
            max_retries: Maximum retry attempts (default from config)
        
        Returns:
            task_id: Unique identifier for the submitted task
        """
        task_id = str(uuid.uuid4())
        payload = json.dumps({'func': func_name, 'args': args})
        max_retries = max_retries if max_retries is not None else config.MAX_RETRIES
        
        self.db.execute("""
            INSERT INTO tasks (task_id, payload, priority, status, max_retries, created_at)
            VALUES (?, ?, ?, 'pending', ?, ?)
        """, (task_id, payload, priority, max_retries, datetime.now()))
        self.db.commit()
        
        return task_id
    
    def get_task_status(self, task_id):
        """Get the current status of a task"""
        cursor = self.db.execute("""
            SELECT status, retry_count, created_at, completed_at
            FROM tasks
            WHERE task_id = ?
        """, (task_id,))
        
        result = cursor.fetchone()
        if result:
            return {
                'task_id': task_id,
                'status': result[0],
                'retry_count': result[1],
                'created_at': result[2],
                'completed_at': result[3]
            }
        return None
    
    def close(self):
        """Close database connection"""
        self.db.close()
