import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_management.settings')
django.setup()

from django.db import connection

cursor = connection.cursor()

cursor.execute("SELECT id, app, name FROM django_migrations ORDER BY id")
print("Before:")
for row in cursor.fetchall():
    print(row)

cursor.execute("DELETE FROM django_migrations WHERE app = 'admin'")
print(f"\nDeleted {cursor.rowcount} admin migrations")

cursor.execute("SELECT id, app, name FROM django_migrations ORDER BY id")
print("\nAfter:")
for row in cursor.fetchall():
    print(row)
