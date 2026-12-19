from django.contrib import admin

from shop.models import Purchase, ShopItem

__all__ = ()


def __dir__():
    return __all__


@admin.register(ShopItem)
class ShopItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'kind', 'price', 'css_class')
    list_filter = ('kind',)


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('user', 'item', 'price', 'is_equipped')
