from functools import partial

from config.tests.race import RaceTestCase
from users.models import CustomUser
from users.services import sync_user


class FirstRequestRaceTest(RaceTestCase):
    def test_parallel_first_requests_create_one_user(self):
        users = self.run_together(*[partial(sync_user, 5, "ann")] * 8)
        self.assertEqual([getattr(user, "pk", user) for user in users], [5] * 8)
        self.assertEqual(CustomUser.objects.count(), 1)
