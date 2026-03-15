from vibeblocks import Flow
from .blocks import verify_install_hmac, exchange_oauth_token, persist_store_config

# Defines the linear flow. If a block fails, the flow stops by default (ABORT)
ShopifyInstallationFlow = Flow(
    name="ShopifyInstallationFlow",
    blocks=[
        verify_install_hmac,
        exchange_oauth_token,
        persist_store_config
    ]
)