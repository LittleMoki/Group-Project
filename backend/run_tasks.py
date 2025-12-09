import os
import django
import time
import schedule

    # Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from api.tasks import process_credits_and_rating

    # Запуск задачи каждую минуту
schedule.every(1).minutes.do(process_credits_and_rating)

print("Background task scheduler started. Press Ctrl+C to exit.")

while True:
	schedule.run_pending()
	time.sleep(1)
