#!/bin/bash
# Initialize the task queue database

echo "Initializing task queue database..."

sqlite3 queue.db < schema.sql

if [ $? -eq 0 ]; then
    echo "Database initialized successfully at queue.db"
    echo ""
    echo "Next steps:"
    echo "  1. Start workers: bash scripts/start_workers.sh"
    echo "  2. Start monitor: python3 src/monitor.py"
    echo "  3. Submit tasks: python3 examples/submit_tasks.py"
else
    echo "Error initializing database"
    exit 1
fi
