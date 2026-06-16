# 服装销售系统

基于 Django 的服装电商平台，包含买家端、商家端和平台管理端三类角色。项目使用 SQLite 作为默认数据库，支持用户注册登录、店铺入驻审核、商品与 SKU 管理、购物车、下单拆单、订单流转、商品评价和后台数据统计。

## 技术栈

- Python
- Django
- SQLite
- Pillow
- Django Template
- ECharts（模板中用于后台图表展示）

## 功能模块

### 买家端

- 手机号注册、手机号登录
- 首页商品浏览
- 商品详情与规格选择
- 加入购物车、购物车数量更新
- 立即购买、购物车合并结算
- 收货地址管理
- 下单后按店铺自动拆单
- 订单列表、取消订单、确认收货
- 商品评价提交
- 申请入驻成为商家

### 商家端

- 商家后台数据看板
- 商品发布，支持 SPU 和多个 SKU
- 商品列表管理
- 商品上下架
- 商品编辑
- 店铺信息设置
- 店铺订单管理
- 商品评价查看与回复

### 平台管理端

- 管理员专属登录
- 平台数据看板
- 店铺入驻审核
- 商品分类管理
- 店铺管理、店铺封禁/恢复
- 商品强制下架
- 平台订单管理、强制取消订单
- 商品评价管理、评价显示/隐藏控制

## 目录结构

```text
Clothing_sales/
├── Clothing_sales/          # Django 项目配置
│   ├── settings.py          # 项目配置、数据库、静态文件、媒体文件
│   ├── urls.py              # 根路由
│   ├── asgi.py
│   └── wsgi.py
├── core/                    # 核心应用
│   ├── models.py            # 用户、店铺、商品、订单、评价等数据模型
│   ├── urls.py              # 三端路由分发
│   ├── User/                # 买家端视图
│   ├── Merchant/            # 商家端视图
│   ├── Manager/             # 平台管理端视图
│   └── migrations/          # 数据库迁移文件
├── templates/               # 页面模板
│   ├── User/
│   ├── Merchant/
│   └── Manager/
├── static/                  # 静态资源
├── media/                   # 上传文件
├── db.sqlite3               # 默认 SQLite 数据库
├── manage.py
└── requirements.txt
```

## 环境要求

建议使用 Python 3.12 或更高版本。项目依赖如下：

```text
django
Pillow
```

## 本地运行

1. 创建并激活虚拟环境：

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 执行数据库迁移：

```bash
python manage.py migrate
```

4. 启动开发服务器：

```bash
python manage.py runserver
```

5. 浏览器访问：

```text
http://127.0.0.1:8000/
```

根路径会自动跳转到买家端首页 `/user/`。

## 主要访问地址

| 模块 | 地址 | 说明 |
| --- | --- | --- |
| 买家首页 | `/user/` | 商品浏览入口 |
| 买家登录 | `/user/login/` | 使用手机号和密码登录 |
| 买家注册 | `/user/register/` | 注册普通买家账号 |
| 购物车 | `/user/cart/` | 查看和结算购物车 |
| 买家订单 | `/user/orders/` | 查看订单、取消订单、确认收货 |
| 申请开店 | `/user/apply-shop/` | 买家提交商家入驻申请 |
| 商家后台 | `/merchant/` | 商家数据看板 |
| 发布商品 | `/merchant/product-publish/` | 新增商品和 SKU |
| 商家订单 | `/merchant/orders/` | 管理店铺订单 |
| 平台后台 | `/manager/` | 管理员数据看板 |
| 管理员登录 | `/manager/login/` | 管理员专属登录入口 |
| 店铺审核 | `/manager/shop-audit/` | 审核商家入驻申请 |
| 分类管理 | `/manager/category/` | 管理商品分类 |

## 角色说明

系统使用自定义用户模型 `core.User`，通过 `role` 字段区分角色：

| role | 角色 | 说明 |
| --- | --- | --- |
| `0` | 普通买家 | 默认注册角色 |
| `1` | 入驻商家 | 店铺审核通过后成为商家 |
| `2` | 平台管理员 | 可进入平台管理端 |

买家端登录使用手机号和密码；平台管理端登录使用用户名和密码，并校验用户角色必须为平台管理员。

## 核心数据模型

- `User`：自定义用户，包含手机号、头像、角色
- `Address`：收货地址
- `Shop`：店铺，包含审核状态、店铺 Logo、审核意见
- `Category`：商品分类，支持父子分类
- `Product`：商品 SPU
- `ProductSKU`：商品规格 SKU，包含颜色、尺码、价格、库存
- `CartItem`：购物车明细
- `Order`：订单主表
- `OrderItem`：订单商品明细
- `ProductReview`：商品评价，支持评分、显示控制和商家回复

## 订单状态

| 状态值 | 状态 |
| --- | --- |
| `1` | 待支付 |
| `2` | 待发货 |
| `3` | 已发货 |
| `4` | 已完成 |
| `5` | 已取消 |

当前下单逻辑会在创建订单后直接进入 `待发货` 状态，并在同一笔结算中按店铺自动拆分成多个订单。

## 店铺状态

| 状态值 | 状态 |
| --- | --- |
| `0` | 待审核 |
| `1` | 营业中 |
| `2` | 已封禁 |
| `3` | 审核驳回 |

## 常用开发命令

```bash
# 创建迁移文件
python manage.py makemigrations

# 应用迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 启动服务
python manage.py runserver

# 检查项目配置
python manage.py check
```

## 配置说明

关键配置位于 `Clothing_sales/settings.py`：

- `LANGUAGE_CODE = "zh-hans"`
- `TIME_ZONE = "Asia/Shanghai"`
- `AUTH_USER_MODEL = "core.User"`
- `DATABASES` 默认使用项目根目录下的 `db.sqlite3`
- `MEDIA_ROOT` 指向 `media/`
- `STATICFILES_DIRS` 指向 `static/`

## 开发注意事项

- 当前配置为开发环境，`DEBUG = True`，生产部署前需要关闭调试模式并替换 `SECRET_KEY`。
- 上传的商品图、SKU 图、店铺 Logo 和用户头像保存在 `media/` 目录。
- 商品分类删除时，如果已有商品关联，会被 Django 的 `PROTECT` 机制阻止。
- 订单创建、扣减库存、清理购物车使用事务处理，避免部分写入导致数据不一致。
- 商家发布商品时需要先存在二级分类，否则商品发布页没有可选分类。
