from django.contrib import admin
from .models import ShopifyAppConfig, ShopifyStore

@admin.register(ShopifyAppConfig)
class ShopifyAppConfigAdmin(admin.ModelAdmin):
    list_display = ('api_version', 'client_id')
    
    # Optional: Logic to ensure only one configuration record exists
    def has_add_permission(self, request):
        if self.model.objects.exists():
            return False
        return super().has_add_permission(request)

@admin.register(ShopifyStore)
class ShopifyStoreAdmin(admin.ModelAdmin):
    list_display = ('shop_domain', 'is_active', 'installed_at', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('shop_domain',)