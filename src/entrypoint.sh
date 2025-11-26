#!/bin/bash
set -e

echo "Waiting for database..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "Database started"

python manage.py migrate

echo "Creating superuser..."
echo "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(email='admin@admin.com').exists():
    User.objects.create_superuser(
        email='admin@admin.com',
        password='admin123',
        first_name='Admin',
        last_name='User', 
        gender='M',
        age=30,
        city='Moscow'
    )
    print('Superuser created successfully!')
else:
    print('Superuser already exists.')
" | python manage.py shell

echo "Starting server..."
exec "$@"