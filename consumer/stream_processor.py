from kafka import KafkaConsumer
from clickhouse_driver import Client
import redis
import json
import time

ch_client = Client(host='localhost', port=9000)
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

ch_client.execute('''
CREATE TABLE IF NOT EXISTS user_events (
    user_id String,
    product_id String,
    event_type String,
    timestamp UInt32,
    price Float32
) ENGINE = MergeTree()
ORDER BY (event_type, timestamp)
PARTITION BY toDate(toDateTime(timestamp))
''')

consumer = KafkaConsumer(
    'user_events',
    bootstrap_servers='localhost:9092',
    value_deserializer=lambda m: json.loads(m.decode()),
    auto_offset_reset='latest',
    enable_auto_commit=False
)

batch = []
last_flush = time.time()

print("Consumer запущен. Ожидание событий...")

for msg in consumer:
    batch.append(msg.value)
    
    if len(batch) >= 1000 or (time.time() - last_flush) > 5:
        if batch:
            ch_client.execute('INSERT INTO user_events VALUES', batch)
            print(f"Вставлено {len(batch)} событий в ClickHouse")
        
        now = int(time.time())
        top_query = '''
        SELECT product_id, count() AS cnt
        FROM user_events
        WHERE event_type IN ('view', 'cart')
          AND timestamp > %(ts)s
        GROUP BY product_id
        ORDER BY cnt DESC
        LIMIT 10
        '''
        try:
            top = ch_client.execute(top_query, {'ts': now - 300})
            redis_client.delete('top_products_last_5min')
            for prod, cnt in top:
                redis_client.zadd('top_products_last_5min', {prod: cnt})
            redis_client.expire('top_products_last_5min', 300)
            print("Redis топ обновлён")
        except Exception as e:
            print(f"Ошибка обновления Redis: {e}")
        
        batch = []
        last_flush = time.time()
    
    consumer.commit()
