# Flask-SQLAlchemy ORM 详细使用教程

## 目录
1. [什么是ORM](#什么是orm)
2. [基础配置](#基础配置)
3. [定义模型（Model）](#定义模型model)
4. [数据库操作（CRUD）](#数据库操作crud)
5. [查询操作](#查询操作)
6. [关系映射](#关系映射)
7. [实际应用示例](#实际应用示例)

---

## 什么是ORM

**ORM (Object-Relational Mapping)** 是对象关系映射的缩写，它将：
- **数据库表** → **Python类**
- **表的行** → **类的实例（对象）**
- **表的列** → **类的属性**

### 优势
- ✅ 不需要写SQL语句
- ✅ 类型安全，IDE可以自动补全
- ✅ 代码更易读、易维护
- ✅ 自动处理数据库连接和事务

### 对比：传统方式 vs ORM

**传统方式（直接SQL）：**
```python
# 需要写SQL
cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
user_data = cursor.fetchone()
```

**ORM方式：**
```python
# 面向对象，更直观
user = User.query.filter_by(username=username).first()
```

---

## 基础配置

### 1. 安装依赖
```bash
pip install Flask-SQLAlchemy
```

### 2. 初始化数据库对象

```python
# models.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()  # 创建数据库对象
```

### 3. 配置数据库连接

```python
# app.py
from flask import Flask
from models import db

app = Flask(__name__)

# 配置数据库URI
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///4s_store.db'
# SQLite示例，其他数据库：
# MySQL: 'mysql://user:password@localhost/dbname'
# PostgreSQL: 'postgresql://user:password@localhost/dbname'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # 禁用修改跟踪（性能优化）

# 初始化数据库
db.init_app(app)

# 创建所有表
with app.app_context():
    db.create_all()
```

---

## 定义模型（Model）

### 基本模型结构

模型类必须继承 `db.Model`，每个属性对应数据库表的一列。

```python
class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'  # 指定表名（可选，默认使用类名的小写）
    
    # 定义列
    id = db.Column(db.String(36), primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
```

### 列类型（Column Types）

| SQLAlchemy类型 | Python类型 | 说明 |
|---------------|-----------|------|
| `db.String(长度)` | str | 可变长度字符串 |
| `db.Text` | str | 长文本 |
| `db.Integer` | int | 整数 |
| `db.Float` | float | 浮点数 |
| `db.Boolean` | bool | 布尔值 |
| `db.DateTime` | datetime | 日期时间 |
| `db.Date` | date | 日期 |
| `db.Time` | time | 时间 |

### 列选项（Column Options）

```python
id = db.Column(
    db.String(36),           # 类型
    primary_key=True,        # 主键
    unique=True,            # 唯一约束
    nullable=False,         # 不允许NULL
    default='default_value', # 默认值
    index=True,             # 创建索引（提高查询速度）
    autoincrement=True      # 自动递增（仅整数）
)
```

### 项目中的实际例子

```python
class User(db.Model):
    __tablename__ = 'users'
    
    # 主键：使用UUID字符串
    id = db.Column(
        db.String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    
    # 用户名：唯一、非空、有索引
    username = db.Column(
        db.String(80), 
        unique=True, 
        nullable=False, 
        index=True
    )
    
    # 密码哈希：非空
    password_hash = db.Column(db.String(255), nullable=False)
    
    # 全名：可为空
    full_name = db.Column(db.String(100))
    
    # 角色：有默认值
    role = db.Column(db.String(20), default='sales')
    
    # 创建时间：自动设置
    created_at = db.Column(db.DateTime, default=datetime.now)
```

---

## 数据库操作（CRUD）

### C - Create（创建）

#### 方法1：创建对象后添加
```python
# 创建用户对象
user = User(
    username='john',
    password_hash='hashed_password',
    full_name='John Doe',
    role='sales'
)

# 添加到会话
db.session.add(user)

# 提交到数据库
db.session.commit()
```

#### 方法2：批量添加
```python
users = [
    User(username='user1', password_hash='hash1'),
    User(username='user2', password_hash='hash2'),
    User(username='user3', password_hash='hash3')
]

db.session.add_all(users)
db.session.commit()
```

#### 项目中的实际例子
```python
# blueprints/auth.py - 注册用户
user = User(
    username=username,
    password_hash=hash_password(password),
    full_name=full_name,
    role='sales'
)

db.session.add(user)
db.session.commit()
```

### R - Read（读取/查询）

详见下面的"查询操作"章节。

### U - Update（更新）

```python
# 1. 先查询到对象
user = User.query.get(user_id)  # 或 User.query.filter_by(id=user_id).first()

# 2. 修改属性
user.full_name = 'New Name'
user.role = 'manager'

# 3. 提交更改
db.session.commit()
```

#### 项目中的实际例子
```python
# blueprints/cars.py - 更新车辆状态
car = Car.query.get(car_id)
car.status = 'sold'  # 修改状态
db.session.commit()
```

### D - Delete（删除）

```python
# 1. 查询到对象
user = User.query.get(user_id)

# 2. 删除
db.session.delete(user)

# 3. 提交
db.session.commit()
```

#### 批量删除
```python
# 删除所有过期的会话
expired_sessions = Session.query.filter(Session.expiry < datetime.now()).all()
for session in expired_sessions:
    db.session.delete(session)
db.session.commit()
```

---

## 查询操作

### 基础查询方法

#### 1. `query.get(id)` - 根据主键查询
```python
# 查询ID为'123'的用户
user = User.query.get('123')
# 如果不存在，返回 None
```

#### 2. `query.all()` - 查询所有记录
```python
# 查询所有用户
all_users = User.query.all()
# 返回列表：[User对象1, User对象2, ...]
```

#### 3. `query.first()` - 查询第一条记录
```python
# 查询第一条记录
first_user = User.query.first()
```

#### 4. `query.count()` - 统计数量
```python
# 统计用户总数
user_count = User.query.count()
```

### 过滤查询（Filter）

#### `filter_by()` - 等值过滤（简单）
```python
# 查询用户名为'admin'的用户
user = User.query.filter_by(username='admin').first()

# 查询角色为'sales'的所有用户
sales_users = User.query.filter_by(role='sales').all()

# 多条件
user = User.query.filter_by(username='admin', role='manager').first()
```

#### `filter()` - 复杂过滤（灵活）
```python
from sqlalchemy import and_, or_, not_

# 等于
users = User.query.filter(User.role == 'sales').all()

# 不等于
users = User.query.filter(User.role != 'admin').all()

# 大于/小于
cars = Car.query.filter(Car.price > '500000').all()

# LIKE（模糊查询）
users = User.query.filter(User.username.like('%admin%')).all()

# IN（在列表中）
users = User.query.filter(User.role.in_(['sales', 'manager'])).all()

# 多条件 AND
users = User.query.filter(
    User.role == 'sales',
    User.full_name.isnot(None)
).all()

# 多条件 OR
users = User.query.filter(
    or_(
        User.role == 'sales',
        User.role == 'manager'
    )
).all()

# 日期范围
from datetime import datetime, timedelta
yesterday = datetime.now() - timedelta(days=1)
recent_sales = Sale.query.filter(Sale.sale_date >= yesterday).all()
```

### 排序（Order By）

```python
# 升序
users = User.query.order_by(User.created_at).all()

# 降序
users = User.query.order_by(User.created_at.desc()).all()

# 多字段排序
cars = Car.query.order_by(Car.brand, Car.price.desc()).all()
```

### 限制和分页（Limit & Offset）

```python
# 限制数量
cars = Car.query.limit(10).all()

# 跳过前N条（用于分页）
cars = Car.query.offset(10).limit(10).all()  # 第2页，每页10条

# 项目中的例子：首页显示前3辆车
available_cars = Car.query.filter_by(status='available').limit(3).all()
```

### 链式查询

可以组合多个查询方法：

```python
# 查询可用车辆，按价格降序，取前5个
cars = Car.query\
    .filter_by(status='available')\
    .order_by(Car.price.desc())\
    .limit(5)\
    .all()
```

### 项目中的实际例子

```python
# blueprints/auth.py - 登录时查询用户
user = User.query.filter_by(username=username).first()

# blueprints/cars.py - 查询所有可用车辆
available_cars = Car.query.filter_by(status='available').all()

# blueprints/user.py - 查询用户的销售记录
user_sales = Sale.query.filter_by(salesperson_id=user['id']).all()

# blueprints/main.py - 首页显示前3辆车
available_cars = Car.query.filter_by(status='available').limit(3).all()
```

---

## 关系映射

ORM的强大之处在于可以定义表之间的关系，并自动处理关联查询。

### 外键（ForeignKey）

```python
class Sale(db.Model):
    # 定义外键：关联到cars表的id列
    car_id = db.Column(
        db.String(36), 
        db.ForeignKey('cars.id'),  # 外键约束
        nullable=False
    )
    
    # 定义外键：关联到users表的id列
    salesperson_id = db.Column(
        db.String(36), 
        db.ForeignKey('users.id'),
        nullable=False
    )
```

### 关系（Relationship）

#### 一对多关系（One-to-Many）

一个用户可以有多个销售记录：

```python
class User(db.Model):
    # ... 其他字段 ...
    
    # 定义关系：一个用户有多个销售记录
    sales = db.relationship(
        'Sale',                    # 关联的模型类名
        backref='salesperson',     # 在Sale模型中创建反向引用
        lazy='dynamic'             # 延迟加载方式
    )
```

**使用关系：**
```python
# 获取用户的所有销售记录
user = User.query.get(user_id)
user_sales = user.sales.all()  # 返回该用户的所有Sale对象

# 反向引用：从销售记录获取销售人员
sale = Sale.query.get(sale_id)
salesperson = sale.salesperson  # 自动获取关联的User对象
salesperson_name = sale.salesperson.full_name
```

#### 多对一关系（Many-to-One）

多个销售记录属于一个车辆：

```python
class Sale(db.Model):
    # ... 其他字段 ...
    car_id = db.Column(db.String(36), db.ForeignKey('cars.id'))

class Car(db.Model):
    # ... 其他字段 ...
    
    # 定义关系：一个车辆有多个销售记录
    sales = db.relationship('Sale', backref='car', lazy='dynamic')
```

**使用关系：**
```python
# 从销售记录获取车辆信息
sale = Sale.query.get(sale_id)
car = sale.car  # 自动获取关联的Car对象
car_brand = sale.car.brand

# 从车辆获取所有销售记录
car = Car.query.get(car_id)
all_sales = car.sales.all()
```

### lazy 参数说明

| lazy值 | 说明 | 使用场景 |
|--------|------|---------|
| `'select'` | 默认，立即加载 | 关系数据总是需要时使用 |
| `'dynamic'` | 返回查询对象，不立即加载 | 需要过滤/分页时使用 |
| `'joined'` | 使用JOIN立即加载 | 减少查询次数 |
| `'subquery'` | 使用子查询加载 | 复杂查询优化 |

**示例对比：**
```python
# lazy='select' - 立即加载所有
user.sales  # 返回列表：[Sale1, Sale2, ...]

# lazy='dynamic' - 返回查询对象
user.sales  # 返回查询对象，可以继续过滤
user.sales.filter_by(sale_price='500000').all()  # 可以继续查询
```

### 级联删除（Cascade）

```python
class User(db.Model):
    # ... 其他字段 ...
    
    # cascade='all, delete-orphan' 表示：
    # - 删除用户时，自动删除所有关联的会话
    sessions = db.relationship(
        'Session', 
        backref='user', 
        lazy='dynamic',
        cascade='all, delete-orphan'  # 级联删除
    )
```

**效果：**
```python
# 删除用户时，自动删除该用户的所有会话
user = User.query.get(user_id)
db.session.delete(user)  # 会自动删除所有关联的Session
db.session.commit()
```

### 项目中的关系示例

```python
# models.py

class User(db.Model):
    # 一个用户有多个销售记录
    sales = db.relationship('Sale', backref='salesperson', lazy='dynamic')
    # 一个用户有多个会话
    sessions = db.relationship('Session', backref='user', lazy='dynamic', 
                              cascade='all, delete-orphan')

class Car(db.Model):
    # 一个车辆有多个销售记录
    sales = db.relationship('Sale', backref='car', lazy='dynamic')

class Sale(db.Model):
    # 外键：关联车辆
    car_id = db.Column(db.String(36), db.ForeignKey('cars.id'))
    # 外键：关联销售人员
    salesperson_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    # 通过backref自动获得：
    # - sale.car (Car对象)
    # - sale.salesperson (User对象)
```

---

## 实际应用示例

### 示例1：用户登录（blueprints/auth.py）

```python
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 1. 查询用户
        user = User.query.filter_by(username=username).first()
        
        # 2. 验证密码
        if not user or not user.check_password(password):
            return render_template('login.html', error='用户名或密码错误')
        
        # 3. 创建会话
        session_id = create_session(user.id)
        
        return redirect(url_for('main.index'))
```

### 示例2：车辆销售（blueprints/cars.py）

```python
@cars_bp.route('/api/car/<car_id>/sell', methods=['POST'])
def sell_car(car_id):
    user = get_current_user(session_id)
    
    # 1. 查询车辆
    car = Car.query.get(car_id)
    if not car:
        return jsonify({'success': False, 'message': '车辆不存在'})
    
    # 2. 检查状态
    if car.status != 'available':
        return jsonify({'success': False, 'message': '车辆已售出'})
    
    # 3. 更新车辆状态
    car.status = 'sold'
    
    # 4. 创建销售记录
    sale = Sale(
        car_id=car_id,
        salesperson_id=user['id'],
        sale_price=car.price
    )
    
    # 5. 保存到数据库
    db.session.add(sale)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '销售成功'})
```

### 示例3：查询用户销售记录（blueprints/user.py）

```python
@user_bp.route('/profile')
def profile():
    user = get_current_user(session_id)
    
    # 查询当前用户的所有销售记录
    user_sales = Sale.query.filter_by(salesperson_id=user['id']).all()
    
    # 转换为字典列表
    sales_list = [sale.to_dict() for sale in user_sales]
    
    return render_template('profile.html', sales=sales_list)
```

### 示例4：使用关系查询

```python
# 获取用户及其所有销售记录
user = User.query.get(user_id)

# 方法1：使用关系（推荐）
user_sales = user.sales.all()  # 通过关系直接访问

# 方法2：使用外键查询
user_sales = Sale.query.filter_by(salesperson_id=user_id).all()

# 获取销售记录及其关联的车辆和销售人员
sale = Sale.query.get(sale_id)
car_name = sale.car.brand + ' ' + sale.car.model  # 通过backref访问
salesperson_name = sale.salesperson.full_name      # 通过backref访问
```

---

## 事务管理

### 基本事务

```python
try:
    # 多个操作
    user = User(username='new_user', ...)
    db.session.add(user)
    
    car = Car(brand='BMW', ...)
    db.session.add(car)
    
    # 提交事务
    db.session.commit()
except Exception as e:
    # 发生错误时回滚
    db.session.rollback()
    print(f"错误: {e}")
```

### 项目中的使用

所有数据库修改操作都需要：
1. `db.session.add()` - 添加到会话
2. `db.session.commit()` - 提交到数据库

```python
# 创建
user = User(...)
db.session.add(user)
db.session.commit()

# 更新
user.full_name = 'New Name'
db.session.commit()  # 修改后直接提交

# 删除
db.session.delete(user)
db.session.commit()
```

---

## 模型方法

可以在模型类中定义自定义方法：

```python
class User(db.Model):
    # ... 字段定义 ...
    
    def check_password(self, password):
        """验证密码"""
        return self.password_hash == hashlib.sha256(password.encode()).hexdigest()
    
    def to_dict(self):
        """转换为字典（用于JSON序列化）"""
        return {
            'id': self.id,
            'username': self.username,
            'full_name': self.full_name,
            'role': self.role
        }
    
    def is_manager(self):
        """判断是否为管理员"""
        return self.role == 'manager'
```

**使用：**
```python
user = User.query.get(user_id)
if user.check_password('password123'):
    print("密码正确")

user_dict = user.to_dict()  # 转换为字典
```

---

## 总结

### ORM的核心优势
1. **类型安全** - IDE可以自动补全
2. **代码简洁** - 不需要写SQL
3. **关系管理** - 自动处理表之间的关联
4. **数据库无关** - 可以轻松切换数据库

### 常用模式
```python
# 查询单个
obj = Model.query.get(id)
obj = Model.query.filter_by(field=value).first()

# 查询多个
objs = Model.query.filter_by(field=value).all()
objs = Model.query.filter(Model.field > value).all()

# 创建
obj = Model(field1=value1, field2=value2)
db.session.add(obj)
db.session.commit()

# 更新
obj.field = new_value
db.session.commit()

# 删除
db.session.delete(obj)
db.session.commit()
```

### 最佳实践
1. ✅ 总是使用 `db.session.commit()` 提交更改
2. ✅ 使用 `try-except` 处理数据库错误
3. ✅ 在模型类中定义 `to_dict()` 方法便于序列化
4. ✅ 使用关系（relationship）而不是手动JOIN
5. ✅ 合理使用索引（index=True）提高查询性能

---

希望这个教程帮助你理解ORM的使用！如有问题，请参考项目中的实际代码。

