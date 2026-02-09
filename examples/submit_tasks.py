"""Example: Submit sample tasks to the queue"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.client import TaskClient
import random


def main():
    client = TaskClient()
    
    print("Submitting sample tasks to the queue...\n")
    
    # Submit data processing tasks
    print("Submitting 15 data processing tasks...")
    for i in range(15):
        client.submit_task(
            func_name='process_data',
            args={'id': i, 'value': i * 10},
            priority=0
        )
    
    # Submit high-priority email tasks
    print("Submitting 5 email tasks (high priority)...")
    for i in range(5):
        client.submit_task(
            func_name='send_email',
            args={
                'to': f'user{i}@example.com',
                'subject': f'Important Report {i}',
                'body': 'Please review the attached report.'
            },
            priority=10
        )
    
    # Submit order processing tasks
    print("Submitting 10 order processing tasks...")
    print("(Some may fail randomly to demonstrate retry logic)")
    for i in range(10):
        client.submit_task(
            func_name='process_order',
            args={
                'order_id': 1000 + i,
                'amount': random.randint(50, 500)
            },
            priority=5
        )
    
    # Submit report generation tasks
    print("Submitting 5 report generation tasks...")
    report_types = ['sales', 'inventory', 'financial', 'customer', 'performance']
    for i, report_type in enumerate(report_types):
        client.submit_task(
            func_name='generate_report',
            args={
                'report_type': report_type,
                'user_id': f'user_{i}'
            },
            priority=3
        )
    
    # Submit cleanup tasks
    print("Submitting 5 cleanup tasks...")
    for i in range(5):
        client.submit_task(
            func_name='cleanup_task',
            args={
                'resource_id': f'resource_{i}',
                'resource_type': 'cache'
            },
            priority=1
        )
    
    print("\nSuccessfully submitted 40 tasks total")
    print("\nCheck the other terminals to see:")
    print("  - Workers executing tasks")
    print("  - Monitor showing live stats")
    
    client.close()


if __name__ == '__main__':
    main()
