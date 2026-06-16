from django.shortcuts import redirect
from django.contrib.auth import logout as auth_logout
from django.contrib import messages

def logout_view(request):
    """处理退出登录的逻辑"""
    auth_logout(request)
    messages.success(request, "您已成功退出登录。")
    return redirect('user:login')