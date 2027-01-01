from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from shop.models import Chapter, Product


class DemoTest(TestCase):
    def demo(self):
        call_command("demo", stdout=StringIO())
        return list(Product.objects.values())

    def test_a_second_run_leaves_the_products_as_they_are(self):
        self.assertEqual(len(self.demo()), 7)
        Product.objects.update(title_en="Mine", is_active=False)
        changed = list(Product.objects.values())
        self.assertEqual(self.demo(), changed)
        self.assertEqual(Chapter.objects.count(), 12)

    def test_every_recipe_is_complete_in_both_languages(self):
        self.demo()
        for chapter in Chapter.objects.all():
            with self.subTest(chapter.title_en):
                chapter.full_clean()
                english, russian = chapter.text_en.splitlines(), chapter.text_ru.splitlines()
                self.assertEqual(len(english), len(russian))
                self.assertGreater(len(english), 3)
