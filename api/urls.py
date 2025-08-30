

from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import health, TenantViewSet, ProjectViewSet, IssueViewSet

router = DefaultRouter()
router.register(r'tenants', TenantViewSet, basename='tenant')    # for local testing
router.register(r'issues', IssueViewSet, basename='issue')
router.register(r'projects', ProjectViewSet, basename='project')

urlpatterns = [
    path('health/', health, name='health'),
]

urlpatterns += router.urls  # /issues/, /issues/{id}/

# DEBUG: show what routes the router registered
try:
    print("DEBUG router routes:", [getattr(p.pattern, "_route", str(p.pattern)) for p in router.urls])
except Exception as e:
    print("DEBUG router error:", e)


