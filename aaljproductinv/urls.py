from django.conf import settings
from django.conf.urls.static import static
# from rest_framework_jwt.views import obtain_jwt_token, refresh_jwt_token
# from django.conf.urls import url
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    # path('api/', include('products.urls')),
    # path('api/', include('customer.urls')),
    # path('api/', include('order.urls')),
    # path(r'api-token-auth/', obtain_jwt_token),
    # path(r'api-token-refresh/', refresh_jwt_token),
]

if settings.DEBUG:
        urlpatterns += static(settings.MEDIA_URL,
                              document_root=settings.MEDIA_ROOT)



