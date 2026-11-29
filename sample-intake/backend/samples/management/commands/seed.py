from django.core.management.base import BaseCommand
from samples.seed import seed

class Command(BaseCommand):
    help = "Wipe and re-seed panels and samples."
    def handle(self, *args, **options):
        seed()
