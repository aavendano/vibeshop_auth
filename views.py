from django.http import JsonResponse, HttpResponseBadRequest
from django.views import View
from vibeblocks import execute_flow
from .flows import ShopifyInstallationFlow
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from vibeblocks import execute_flow
from .flows import ShopifyInstallationFlow
from .models import ShopifyAppConfig

class InstallView(View):
    """
    Entry point for installing the app.
    Receives ?shop=my-store.myshopify.com
    """
    def get(self, request):
        shop_domain = request.GET.get('shop')
        if not shop_domain:
            return HttpResponseBadRequest("Missing 'shop' parameter.")

        config = ShopifyAppConfig.objects.first()
        if not config:
            return HttpResponseBadRequest("The app is not configured in the database.")

        # Build our own callback URL dynamically
        redirect_uri = request.build_absolute_uri(reverse('vibeshop_auth:callback'))
        
        # Optional in VibeBlocks: generate a 'nonce' (state) of security here
        state = "vibe_secure_nonce_123" 

        # Redirect to Shopify's OAuth
        auth_url = (
            f"https://{shop_domain}/admin/oauth/authorize"
            f"?client_id={config.client_id}"
            f"&scope={config.default_scopes}"
            f"&redirect_uri={redirect_uri}"
            f"&state={state}"
            f"&grant_options[]=" # Offline token por defecto
        )
        return redirect(auth_url)

class CallbackView(View):
    def get(self, request):
        shop_domain = request.GET.get('shop')
        auth_code = request.GET.get('code')
        hmac_received = request.GET.get('hmac')
        
        if not all([shop_domain, auth_code, hmac_received]):
            return HttpResponseBadRequest("Missing required parameters from Shopify.")

        # Reconstruct the query string without the hmac for validation (Shopify requirement)
        query_dict = request.GET.copy()
        query_dict.pop('hmac', None)
        query_string = query_dict.urlencode()

        # 1. Prepare the initial context
        initial_data = {
            'shop_domain': shop_domain,
            'auth_code': auth_code,
            'hmac_received': hmac_received,
            'query_string': query_string
        }

        # 2. VibeBlocks takes control
        result = execute_flow(ShopifyInstallationFlow, data=initial_data)

        if result.status == "SUCCESS":
            # Here ideally you redirect to the embedded frontend of the app
            return JsonResponse({"status": "Installation completed", "store": shop_domain})
        else:
            # result.errors contains the exact trace of which block failed
            return JsonResponse({"status": "Installation error", "errors": result.errors}, status=403)
