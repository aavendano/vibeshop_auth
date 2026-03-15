import hashlib
import hmac
import requests
from django.conf import settings
from vibeblocks import block, ExecutionContext
from .models import ShopifyAppConfig, ShopifyStore

@block(name="VerifyInstallHMAC", description="Validates cryptographically that the request comes from Shopify")
def verify_install_hmac(ctx: ExecutionContext):
    """
    Expects in ctx.data:
    - 'query_string': str (the raw query string received in the callback)
    - 'hmac_received': str (the value of the hmac parameter)
    """
    config = ShopifyAppConfig.objects.first()
    if not config:
        raise ValueError("ShopifyAppConfig is not configured in the database.")

    query_string = ctx.data.get('query_string')
    hmac_received = ctx.data.get('hmac_received')

    # Logic to validate HMAC from Shopify (simplified for the block)
    secret = config.client_secret.encode('utf-8')
    # Note: In production, make sure to remove the 'hmac=' parameter from the query_string before hashing
    hash_calculado = hmac.new(secret, query_string.encode('utf-8'), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(hash_calculado, hmac_received):
        raise PermissionError("HMAC validation failed. Unreliable origin.")
    
    return True

@block(name="ExchangeOAuthToken", description="Exchanges the temporary auth_code for a permanent access token")
def exchange_oauth_token(ctx: ExecutionContext):
    """
    Espera en ctx.data:
    - 'shop_domain': str
    - 'auth_code': str
    """
    config = ShopifyAppConfig.objects.first()
    shop_domain = ctx.data.get('shop_domain')
    auth_code = ctx.data.get('auth_code')

    url = f"https://{shop_domain}/admin/oauth/access_token"
    payload = {
        "client_id": config.client_id,
        "client_secret": config.client_secret,
        "code": auth_code
    }

    response = requests.post(url, json=payload)
    response.raise_for_status() # Raises exception if status is not 2xx
    
    data = response.json()
    # Inject the result back into the context for the next block
    ctx.data['access_token_result'] = data.get('access_token')
    ctx.data['granted_scopes'] = data.get('scope')
    
    return True

@block(name="PersistStoreConfig", description="Stores or updates the store's token in the local database")
def persist_store_config(ctx: ExecutionContext):
    """
    Expects in ctx.data:
    - 'shop_domain': str
    - 'access_token_result': str (injected by the previous block)
    """
    shop_domain = ctx.data.get('shop_domain')
    access_token = ctx.data.get('access_token_result')

    store, created = ShopifyStore.objects.update_or_create(
        shop_domain=shop_domain,
        defaults={
            'access_token': access_token,
            'is_active': True
        }
    )
    
    ctx.data['store_id'] = store.id
    return f"Store {shop_domain} successfully persisted."