# REAP – RealTime Event Analytics Platform

## Запуск проекта в PowerShell

1. Установить зависимости:
   pip install -r requirements.txt

2. Запустить контейнеры:
   docker-compose up -d

3. В трёх разных окнах терминала выполнить:
   
   Окно 1 (Генератор):
   python .\producer\event_generator.py
   
   Окно 2 (Consumer):
   python .\consumer\stream_processor.py
   
   Окно 3 (API):
   python .\api\app.py

## Проверка работы

- http://localhost:5000/top_products
- http://localhost:5000/stats/view/24
- http://localhost:5000/health
