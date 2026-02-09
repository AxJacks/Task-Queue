"""Interactive Demo: Step-by-step demonstration of task queue features"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.client import TaskClient
import time


def main():
    client = TaskClient()
    
    print("INTERACTIVE TASK QUEUE DEMO")
    print("=" * 60)
    print()
    
    # Demo 1: Single task submission
    print("Demo 1: Submitting a single task")
    print("-" * 40)
    task_id = client.submit_task('process_data', {'id': 1, 'value': 100})
    print(f"Task submitted with ID: {task_id[:8]}...")
    print("Watch workers terminal for execution")
    time.sleep(3)
    print()
    
    # Demo 2: Priority demonstration
    print("Demo 2: Priority-based execution")
    print("-" * 40)
    print("Submitting low-priority task first...")
    client.submit_task('cleanup_task', {'resource_id': 'temp', 'resource_type': 'cache'}, priority=0)
    time.sleep(0.5)
    
    print("Now submitting HIGH priority task...")
    client.submit_task('send_email', {'to': 'urgent@example.com', 'subject': 'URGENT'}, priority=100)
    print("High priority task should execute first")
    time.sleep(3)
    print()
    
    # Demo 3: Batch submission
    print("Demo 3: Batch task submission")
    print("-" * 40)
    print("Submitting 20 tasks rapidly...")
    start = time.time()
    for i in range(20):
        client.submit_task('process_data', {'id': i, 'value': i * 5})
    elapsed = time.time() - start
    print(f"Submitted 20 tasks in {elapsed:.3f} seconds")
    print("Monitor terminal will show throughput metrics")
    time.sleep(3)
    print()
    
    # Demo 4: Different task types
    print("Demo 4: Multiple task types")
    print("-" * 40)
    print("Submitting diverse workload...")
    
    client.submit_task('process_order', {'order_id': 9999, 'amount': 299.99})
    print("  Order processing task")
    
    client.submit_task('generate_report', {'report_type': 'sales', 'user_id': 'demo_user'})
    print("  Report generation task")
    
    client.submit_task('send_email', {'to': 'customer@example.com', 'subject': 'Order Confirmation'})
    print("  Email notification task")
    
    print()
    time.sleep(2)
    
    # Demo 5: Failure and retry
    print("Demo 5: Automatic failure recovery")
    print("-" * 40)
    print("Submitting tasks that may fail...")
    print("(Order processing has 15% random failure rate)")
    for i in range(5):
        client.submit_task('process_order', {'order_id': 2000 + i, 'amount': 150})
    print("Watch workers terminal for retry attempts")
    print()
    
    print("=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print("\nKey observations:")
    print("  - High-priority tasks execute before low-priority")
    print("  - Failed tasks automatically retry with backoff")
    print("  - Multiple workers process tasks concurrently")
    print("  - Monitor tracks all statistics in real-time")
    
    client.close()


if __name__ == '__main__':
    main()
