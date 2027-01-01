from concurrent.futures import ThreadPoolExecutor
from unittest import skipUnless

from django.db import connection
from django.test import TransactionTestCase


@skipUnless(connection.vendor == "postgresql", "SQLite runs one writer at a time")
class RaceTestCase(TransactionTestCase):
    def run_together(self, *jobs) -> list:
        """Results in the order of the jobs. An error comes back as a result."""

        def work(job):
            try:
                return job()
            except Exception as error:
                return error
            finally:
                connection.close()

        with ThreadPoolExecutor(len(jobs)) as pool:
            return list(pool.map(work, jobs))
