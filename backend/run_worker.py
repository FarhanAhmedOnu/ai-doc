import sys
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)

# 1. Load the queue
from app.queue import huey

# 2. Import tasks so they register with the queue
import app.tasks  

print("=" * 50)
print("✅ WORKER READY. Waiting for jobs... (Ctrl+C to stop)")
print("=" * 50)

# 3. Start the consumer
from huey.consumer import Consumer
consumer = Consumer(huey, workers=1, worker_type="thread")
consumer.run()