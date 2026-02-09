# System Architecture

## Overview

A distributed job processing system with fault tolerance, automatic retry logic, and worker health monitoring. Design emphasizes reliability, observability, and operational simplicity.

## Core Components

### 1. Task Queue (SQLite)

Central state store and message broker.

**Schema:**
- `tasks` - Queue with task metadata and status
- `workers` - Worker registry with heartbeat timestamps  
- `dead_letter_queue` - Permanently failed tasks

**Why SQLite:**
- Zero configuration
- ACID guarantees for atomicity
- Sufficient for 500-1000 tasks/sec
- Persistent across restarts

**Limitations:**
- Write concurrency limited
- Not suitable for >10K tasks/sec
- Would migrate to PostgreSQL/Redis for production

### 2. Workers

Execute tasks from the queue. Each worker is a separate Python process (multiprocessing).

**Execution Flow:**
1. Poll database for next task (priority-ordered)
2. Atomically mark as "in_progress" 
3. Execute task function
4. On success: Mark "completed"
5. On failure: Retry or move to DLQ

**Concurrency:**
- Multiprocessing for true parallelism
- Independent database connections
- SQLite row-level locking prevents races

### 3. Monitor

Detects and recovers from worker failures.

**Health Monitoring:**
- Workers send heartbeats every 3 seconds
- Monitor checks timestamps every 5 seconds
- Workers missing >10 seconds marked dead

**Recovery:**
- Dead workers' tasks reset to "pending"
- Alive workers pick up reassigned tasks
- No manual intervention required

**Metrics:**
- Queue depth, throughput, worker health
- Task lifecycle timing
- Bottleneck identification

### 4. Client

Submit tasks to the queue.

**API:**
```python
client.submit_task(
    func_name='process_order',
    args={'order_id': 123},
    priority=5,
    max_retries=3
)
```

## Failure Recovery

### Retry Logic (Exponential Backoff)

Retries failed tasks with increasing delays to prevent thundering herd.

**Backoff sequence:**
```python
backoff = INITIAL_BACKOFF * (BACKOFF_MULTIPLIER ** retry_count)
# retry 0: 1s
# retry 1: 2s  
# retry 2: 4s
```

### Dead Letter Queue

After MAX_RETRIES, tasks move to separate DLQ table with error message. Allows manual inspection and debugging.

### Worker Failure Recovery

Heartbeat-based liveness detection. Monitor reassigns orphaned tasks from dead workers. No task loss even if worker crashes mid-execution.

## Task Lifecycle

```
Submitted → Pending → In Progress → Completed
                ↓            ↓
                ↓       Failed → Retry
                ↓            ↓
                ↓       DLQ (after max retries)
                ↓
         Worker dies → Reassigned to Pending
```

## Database Transactions

### Atomic Task Claiming

Multiple workers polling simultaneously must not execute same task.

```python
db.execute("BEGIN IMMEDIATE")  # Acquire write lock
cursor = db.execute("SELECT ... WHERE status='pending' LIMIT 1")
task = cursor.fetchone()
if task:
    db.execute("UPDATE tasks SET status='in_progress' WHERE task_id=?")
    db.commit()
else:
    db.rollback()
```

ACID guarantees ensure only one worker claims each task.

## Scalability

**Current Limits:**
- Write concurrency: ~10 workers
- Throughput: 500-1000 tasks/sec
- Queue depth: Limited by disk space

**Scaling Strategies:**
- PostgreSQL: Better write concurrency
- Redis: In-memory speed
- Partitioning: Separate queues by task type

## Monitoring Metrics

| Metric | Meaning | Action |
|--------|---------|--------|
| Queue depth | Backlog size | Add workers |
| Throughput | Tasks/second | Optimize logic |
| Success rate | Reliability | Check DLQ |
| Worker count | Capacity | Restart dead workers |
| Avg latency | Execution time | Profile tasks |

## Design Decisions

**SQLite:**
- Pro: Zero ops, ACID, persistent
- Con: Limited write concurrency
- Alternative: Redis (faster), PostgreSQL (better concurrency)

**Multiprocessing:**
- Pro: True parallelism, process isolation
- Con: Memory overhead
- Alternative: Asyncio (I/O-bound), Threading (GIL-limited)

**Polling:**
- Pro: Simple, no coordination
- Con: Inefficient when idle
- Alternative: Pub/sub (more efficient)

**JSON Payloads:**
- Pro: Human-readable, flexible
- Con: Larger than binary
- Alternative: Pickle, Protocol Buffers

## Production Considerations

**Current (Development):**
- No authentication
- Workers execute functions from registry
- No input validation

**Production (Future):**
- Add API authentication
- Validate task payloads
- Sandbox execution
- Encrypt sensitive data
- Rate limiting
