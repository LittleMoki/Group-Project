import os
import django
import time
import schedule

    # Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from api.tasks import calculate_interest_and_penalties

    # Запуск задачи каждую минуту
schedule.every(1).minutes.do(calculate_interest_and_penalties)

print("Background task scheduler started. Press Ctrl+C to exit.")

while True:
	schedule.run_pending()
	time.sleep(1)
