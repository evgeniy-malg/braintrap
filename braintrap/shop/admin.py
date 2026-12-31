from django.contrib import admin

from shop.models import Purchase, ShopItem

__all__ = ()


def __dir__():
    return __all__


@admin.register(ShopItem)
class ShopItemAdmin(admin.ModelAdmin):
    list_display = (
        ShopItem.name.field.name,
        ShopItem.kind.field.name,
        ShopItem.price.field.name,
        ShopItem.css_class.field.name,
    )
    list_filter = (ShopItem.kind.field.name,)


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = (
        Purchase.user.field.name,
        Purchase.item.field.name,
        Purchase.price.field.name,
        Purchase.is_equipped.field.name,
    )
