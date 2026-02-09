#!/usr/bin/env python3
"""Load Testing Script - Measures queue throughput and performance under load"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
import argparse
import sqlite3
from src.client import TaskClient
import config


def load_test(num_tasks, num_workers):
    """Run a load test on the task queue"""
    print("=" * 70)
    print("LOAD TEST")
    print("=" * 70)
    print(f"Configuration:")
    print(f"  Tasks to submit: {num_tasks}")
    print(f"  Workers running: {num_workers}")
    print(f"  Max retries per task: {config.MAX_RETRIES}")
    print()
    
    client = TaskClient()
    db = sqlite3.connect(config.DB_PATH)
    
    # Clear previous test data
    print("Clearing previous test data...")
    db.execute("DELETE FROM tasks")
    db.execute("DELETE FROM dead_letter_queue")
    db.commit()
    
    # Submit tasks
    print(f"\nSubmitting {num_tasks} tasks...")
    start_time = time.time()
    
    for i in range(num_tasks):
        if i % 3 == 0:
            client.submit_task('process_data', {'id': i, 'value': i * 10})
        elif i % 3 == 1:
            client.submit_task('send_email', {'to': f'user{i}@test.com', 'subject': 'Test'})
        else:
            client.submit_task('process_order', {'order_id': i, 'amount': 100})
    
    submit_time = time.time() - start_time
    print(f"Submitted {num_tasks} tasks in {submit_time:.2f}s ({num_tasks/submit_time:.1f} tasks/sec)")
    
    # Wait for completion
    print("\nWaiting for task completion...")
    print("(Press Ctrl+C to stop early)\n")
    
    start_processing = time.time()
    last_update = time.time()
    
    try:
        while True:
            cursor = db.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending,
                    SUM(CASE WHEN status = 'in_progress' THEN 1 ELSE 0 END) as in_progress
                FROM tasks
            """)
            stats = cursor.fetchone()
            total, completed, failed, pending, in_progress = stats
            
            if time.time() - last_update >= 2:
                progress = ((completed + failed) / total * 100) if total > 0 else 0
                print(f"Progress: {progress:.1f}% | Completed: {completed} | Failed: {failed} | "
                      f"Pending: {pending} | In-Progress: {in_progress}")
                last_update = time.time()
            
            if completed + failed >= num_tasks:
                break
            
            time.sleep(0.5)
    
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    
    processing_time = time.time() - start_processing
    
    # Calculate final metrics
    print("\n" + "=" * 70)
    print("RESULTS")
    print("=" * 70)
    
    cursor = db.execute("""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
            AVG(CASE 
                WHEN completed_at IS NOT NULL AND started_at IS NOT NULL 
                THEN (julianday(completed_at) - julianday(started_at)) * 86400 
            END) as avg_latency
        FROM tasks
    """)
    
    total, completed, failed, avg_latency = cursor.fetchone()
    
    throughput = completed / processing_time if processing_time > 0 else 0
    success_rate = (completed / total * 100) if total > 0 else 0
    
    print(f"\nTiming:")
    print(f"  Total time: {processing_time:.2f}s")
    print(f"  Submission time: {submit_time:.2f}s")
    
    print(f"\nPerformance:")
    print(f"  Throughput: {throughput:.1f} tasks/second")
    print(f"  Average latency: {avg_latency*1000:.0f}ms" if avg_latency else "  Average latency: N/A")
    
    print(f"\nTask Completion:")
    print(f"  Total submitted: {total}")
    print(f"  Completed: {completed}")
    print(f"  Failed: {failed}")
    print(f"  Success rate: {success_rate:.1f}%")
    
    dlq_count = db.execute("SELECT COUNT(*) FROM dead_letter_queue").fetchone()[0]
    if dlq_count > 0:
        print(f"\nDead Letter Queue: {dlq_count} permanently failed tasks")
    
    print("\n" + "=" * 70)
    
    client.close()
    db.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Load test the task queue')
    parser.add_argument('--tasks', type=int, default=100, 
                       help='Number of tasks to submit (default: 100)')
    parser.add_argument('--workers', type=int, default=5,
                       help='Number of workers running (for display only, default: 5)')
    
    args = parser.parse_args()
    
    load_test(args.tasks, args.workers)
