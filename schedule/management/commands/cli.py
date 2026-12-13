from django.core.management.base import BaseCommand
from schedule.cli import run_cli


class Command(BaseCommand):
    help = 'Запускає інтерактивне консольне меню шкільної системи.'

    def handle(self, *args, **options):
        run_cli()
