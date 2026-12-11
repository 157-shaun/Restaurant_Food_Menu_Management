from django.apps import AppConfig


class FoodmenuConfig(AppConfig):
    name = 'foodmenu'

    def ready(self):
        import foodmenu.signals