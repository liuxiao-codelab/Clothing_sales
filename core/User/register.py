from django.shortcuts import render, redirect
from django.contrib import messages
from core.models import User


def register_view(request):
    """处理 register.html 的表单提交与页面渲染逻辑"""

    # 当用户点击“立即注册”按钮时
    if request.method == 'POST':
        # 1. 抓取表单数据
        username = request.POST.get('username')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # 2. 校验一：两次密码是否一致
        if password != confirm_password:
            messages.error(request, "两次输入的密码不一致，请重新输入！")
            return redirect('user:register')

        # 3. 校验二：用户名是否已被占用
        if User.objects.filter(username=username).exists():
            messages.error(request, "该用户名已被注册，换一个试试吧！")
            return redirect('user:register')

        # 4. 校验三：手机号是否已被注册（防止数据库报唯一性错误）
        if User.objects.filter(phone=phone).exists():
            messages.error(request, "该手机号已绑定其他账号！")
            return redirect('user:register')

        # 5. 校验通过，向数据库写入数据
        try:
            # create_user 是 Django 内置方法，会自动对密码进行加密(哈希)处理
            # 默认写入的 role 是我们在 models 里设置的 default=0 (普通买家)
            User.objects.create_user(username=username, password=password, phone=phone)

            # 注册成功，带着成功信息跳转到登录页
            messages.success(request, "注册成功！请使用手机号和密码登录。")
            return redirect('user:login')

        except Exception as e:
            # 兜底机制：万一数据库出现其他异常，不至于页面崩溃
            messages.error(request, f"注册失败，系统开小差了：{str(e)}")
            return redirect('user:register')

    # 如果是 GET 请求（用户刚在浏览器敲下网址），直接渲染注册页面
    return render(request, 'User/register.html')