from django.utils.deprecation import MiddlewareMixin
from .models import Tenant

class TenantMiddleware(MiddlewareMixin):
    """
    Resolves a tenant from headers:
      - X-API-Key: exact match on Tenant.api_key  (preferred)
      - X-Tenant : integer id of the tenant      (fallback)
    Sets request.tenant = Tenant or None.
    """
    def process_request(self, request):
        request.tenant = None
        api_key = request.headers.get('X-API-Key')
        if api_key:
            request.tenant = Tenant.objects.filter(api_key=api_key).first()
            return
        x_tenant = request.headers.get('X-Tenant')
        if x_tenant:
            try:
                request.tenant = Tenant.objects.get(pk=int(x_tenant))
            except (Tenant.DoesNotExist, ValueError):
                request.tenant = None
