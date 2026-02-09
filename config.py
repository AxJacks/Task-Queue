"""Configuration settings for the task queue system"""

# Database
DB_PATH = 'queue.db'

# Worker settings
DEFAULT_WORKER_COUNT = 5
POLL_INTERVAL = 0.5
HEARTBEAT_INTERVAL = 3

# Retry settings
MAX_RETRIES = 3
INITIAL_BACKOFF = 1
BACKOFF_MULTIPLIER = 2

# Monitor settings
MONITOR_INTERVAL = 5
WORKER_TIMEOUT = 10
STATS_REFRESH = 5
