"""Task function definitions"""

import time
import random


def process_data(id, value):
    """Simulates data processing work"""
    print(f"  Processing data record {id} with value {value}")
    time.sleep(random.uniform(0.1, 0.3))
    result = value * 2
    return {'processed': True, 'id': id, 'result': result}


def send_email(to, subject='Notification', body='Hello'):
    """Simulates sending an email"""
    print(f"  Sending email to {to}: '{subject}'")
    time.sleep(random.uniform(0.1, 0.2))
    return {'sent': True, 'to': to, 'subject': subject}


def process_order(order_id, amount):
    """Simulates order processing with occasional failures"""
    print(f"  Processing order #{order_id} for ${amount:.2f}")
    time.sleep(random.uniform(0.2, 0.4))
    
    # 15% chance of failure to demonstrate retry mechanism
    if random.random() < 0.15:
        raise Exception(f"Payment gateway timeout for order {order_id}")
    
    return {'order_id': order_id, 'status': 'completed', 'amount': amount}


def generate_report(report_type, user_id):
    """Simulates generating a report"""
    print(f"  Generating {report_type} report for user {user_id}")
    time.sleep(random.uniform(0.3, 0.5))
    return {'report_type': report_type, 'user_id': user_id, 'status': 'completed'}


def cleanup_task(resource_id, resource_type):
    """Simulates cleanup/maintenance work"""
    print(f"  Cleaning up {resource_type} resource: {resource_id}")
    time.sleep(random.uniform(0.1, 0.2))
    return {'resource_id': resource_id, 'cleaned': True}


TASK_REGISTRY = {
    'process_data': process_data,
    'send_email': send_email,
    'process_order': process_order,
    'generate_report': generate_report,
    'cleanup_task': cleanup_task,
}
