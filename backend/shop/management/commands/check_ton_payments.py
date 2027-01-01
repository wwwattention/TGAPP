from django.conf import settings
from django.core.management.base import BaseCommand

from shop.services.ton import ChainUnavailable, settle_orders


class Command(BaseCommand):
    help = "Finds TON transfers for orders whose buyer closed the app too early."

    def handle(self, **options):
        if not settings.TON_WALLET:
            return
        try:
            self.stdout.write(f"Settled: {settle_orders()}")
        except ChainUnavailable:
            self.stderr.write("The TON network does not answer, the next run will try again.")
