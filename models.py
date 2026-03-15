from django.db import models

class ShopifyAppConfig(models.Model):
    """
    Global Shopify application configuration.
    Centralizes credentials to avoid hardcoding environment variables.
    """
    client_id = models.CharField(max_length=255, help_text="Shopify API Client ID")
    client_secret = models.CharField(max_length=255, help_text="Shopify API Client Secret")
    api_version = models.CharField(max_length=50, default="2026-01", help_text="Ej: 2026-01")
    default_scopes = models.TextField(
        default="read_products,write_products,read_inventory,write_inventory",
        help_text="List of scopes separated by commas"
    )

    class Meta:
        verbose_name = "Shopify App Config"
        verbose_name_plural = "Shopify App Configs"

    def __str__(self):
        return f"Shopify App Config ({self.api_version})"


class ShopifyStore(models.Model):
    """
    Represents a Shopify store that has installed the app
    and stores its permanent access token (offline token).
    """
    shop_domain = models.CharField(max_length=255, unique=True, help_text="Ej: my-store.myshopify.com")
    access_token = models.CharField(max_length=255, help_text="Permanent access token")
    is_active = models.BooleanField(default=True, help_text="Indicates if the app is still installed")
    installed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Shopify Store"
        verbose_name_plural = "Shopify Stores"

    def __str__(self):
        return f"{self.shop_domain} ({'Activa' if self.is_active else 'Inactiva'})"