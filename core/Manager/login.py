from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib import messages


def login_view(request):
    """平台管理员专属登录逻辑"""

    # 如果管理员已经登录过了，直接跳转到大盘，不用重复登录
    if request.user.is_authenticated and request.user.role == 2:
        return redirect('manager:index')

    if request.method == 'POST':
        # 接收管理员专用的 username（比如 admin001）
        username = request.POST.get('username')
        password = request.POST.get('password')

        # 进行账号密码核对
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # 【终极安检】检查他是不是真的管理员
            if user.role == 2:
                auth_login(request, user)
                # 登录成功，进入管理员大盘
                return redirect('manager:index')
            else:
                # 哪怕账号密码是对的，但如果他是个买家或商家，直接拒绝！
                messages.error(request, "权限不足：此通道仅限平台内部管理员登录！")
                return redirect('manager:login')
        else:
            messages.error(request, "账号或密码错误，请核对后重试！")
            return redirect('manager:login')

    # GET请求：渲染深色系酷炫管理员登录页
    return render(request, 'Manager/login.html')