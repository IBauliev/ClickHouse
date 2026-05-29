from kafka import KafkaProducer
import json
import time
import random
import uuid

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode()
)

event_types = ['view', 'cart', 'purchase']
products = [f"product_{i}" for i in range(1, 101)]

print("Генератор событий запущен. Нажмите Ctrl+C для остановки.")

try:
    while True:
        event = {
            "user_id": str(uuid.uuid4()),
            "product_id": random.choice(products),
            "event_type": random.choices(event_types, weights=[0.7, 0.2, 0.1])[0],
            "timestamp": int(time.time()),
            "price": round(random.uniform(5.0, 500.0), 2)
        }
        producer.send('user_events', value=event)
        print(f"Отправлено: {event}")
        time.sleep(random.uniform(0.05, 0.3))
except KeyboardInterrupt:
    print("Остановка генератора.")
    producer.close()
