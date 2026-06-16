from django.urls import path, include

urlpatterns = [

    # 买家端路由
    path('user/', include('core.User.urls')),

    # 商家端路由
    path('merchant/', include('core.Merchant.urls')),

    # 平台管理端路由
    path('manager/', include('core.Manager.urls')),
]