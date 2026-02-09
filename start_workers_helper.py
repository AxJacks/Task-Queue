#!/usr/bin/env python3
"""Helper script to start multiple worker processes"""

import sys
import os
import multiprocessing

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.worker import start_worker


def main(num_workers):
    processes = []
    
    for i in range(num_workers):
        p = multiprocessing.Process(target=start_worker, args=(f'worker-{i}',))
        p.start()
        processes.append(p)
    
    try:
        for p in processes:
            p.join()
    except KeyboardInterrupt:
        print('\nStopping all workers...')
        for p in processes:
            p.terminate()
        for p in processes:
            p.join()


if __name__ == '__main__':
    num_workers = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    main(num_workers)
