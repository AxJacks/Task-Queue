#!/bin/bash
# Start multiple worker processes

NUM_WORKERS=${1:-5}

echo "Starting $NUM_WORKERS worker processes..."
echo "Press Ctrl+C to stop all workers"
echo ""

python3 start_workers_helper.py $NUM_WORKERS
