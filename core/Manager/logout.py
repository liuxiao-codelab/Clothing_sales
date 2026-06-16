from django.shortcuts import redirect
from django.contrib.auth import logout as auth_logout

def logout_view(request):
    """管理员专属退出逻辑，退出后跳转回管理员登录页"""
    auth_logout(request)
    return redirect('user:login')