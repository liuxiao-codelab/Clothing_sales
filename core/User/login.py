from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib import messages
from core.models import User  # 【新增】需要引入 User 模型来查询手机号


def login_view(request):
    """处理 login.html 的表单提交与页面渲染逻辑"""

    if request.method == 'POST':
        # 1. 获取前端传来的手机号和密码
        phone = request.POST.get('phone')
        password = request.POST.get('password')

        user = None

        # 2. 【核心逻辑】先通过手机号去数据库里找这个用户
        try:
            # 去数据库里捞出手机号匹配的唯一用户
            user_obj = User.objects.get(phone=phone)
            # 如果找到了，就用他内部的 username 和填写的密码去进行安全验证
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            # 如果根据手机号连人都找不到，user 依然是 None
            pass

        # 3. 验证成功
        if user is not None:
            auth_login(request, user)
            messages.success(request, f"欢迎回来，{user.username}！")

            # 根据用户身份重定向到不同路由
            if user.role == 0:
                return redirect('user:index')
            elif user.role == 1:
                return redirect('user:index')
            elif user.role == 2:
                return redirect('manager:index')

                # 4. 验证失败 (查无此手机号，或密码错误)
        else:
            messages.error(request, "手机号未注册或密码错误，请重新输入！")
            return redirect('user:login')

    return render(request, 'User/login.html')