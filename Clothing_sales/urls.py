from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView  # 1. 引入重定向视图

urlpatterns = [
    path('admin/', admin.site.urls),

    # 2. 【核心新增】：当用户访问根目录时，自动跳转到 /user/ 首页
    path('', RedirectView.as_view(url='/user/', permanent=False)),

    path('', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)