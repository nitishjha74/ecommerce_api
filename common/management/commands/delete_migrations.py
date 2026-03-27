import os
import shutil
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Auto-detect Django apps and delete old migration files and __pycache__ folders."

    def handle(self, *args, **options):
        project_root = os.getcwd()  # Assumes you're running from manage.py level
        apps_processed = 0

        for item in os.listdir(project_root):
            app_path = os.path.join(project_root, item)
            if not os.path.isdir(app_path):
                continue

            migrations_path = os.path.join(app_path, 'migrations')
            if not os.path.isdir(migrations_path):
                continue  # Skip if not a Django app (no migrations folder)

            self.stdout.write(self.style.NOTICE(f"Processing app: {item}"))

            # Delete __pycache__ at app level
            pycache_path = os.path.join(app_path, '__pycache__')
            if os.path.isdir(pycache_path):
                shutil.rmtree(pycache_path)
                self.stdout.write(f"🗑️  Deleted app-level __pycache__: {pycache_path}")

            # Delete __pycache__ in migrations/
            mig_pycache = os.path.join(migrations_path, '__pycache__')
            if os.path.isdir(mig_pycache):
                shutil.rmtree(mig_pycache)
                self.stdout.write(f"🗑️  Deleted migrations __pycache__: {mig_pycache}")

            # Delete migration files except __init__.py
            for filename in os.listdir(migrations_path):
                if filename == '__init__.py':
                    continue
                if filename.endswith('.py') or filename.endswith('.pyc'):
                    file_path = os.path.join(migrations_path, filename)
                    os.remove(file_path)
                    self.stdout.write(f"🗑️  Deleted: {file_path}")

            apps_processed += 1

        if apps_processed == 0:
            self.stdout.write(self.style.WARNING("⚠️  No Django apps with migrations/ folder found."))
        else:
            self.stdout.write(self.style.SUCCESS(f"✅ Cleared old migrations and __pycache__ in {apps_processed} apps."))
