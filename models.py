from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import hashlib
import uuid

db = SQLAlchemy()

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100))
    role = db.Column(db.String(20), default='sales')  # manager, sales
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关系
    sales = db.relationship('Sale', backref='salesperson', lazy='dynamic')
    sessions = db.relationship('Session', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def check_password(self, password):
        """验证密码"""
        return self.password_hash == hashlib.sha256(password.encode()).hexdigest()
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'full_name': self.full_name,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Car(db.Model):
    """车辆模型"""
    __tablename__ = 'cars'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    brand = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    year = db.Column(db.String(10))
    color = db.Column(db.String(20))
    price = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='available')  # available, unavailable, sold
    image = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关系
    sales = db.relationship('Sale', backref='car', lazy='dynamic')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'brand': self.brand,
            'model': self.model,
            'year': self.year,
            'color': self.color,
            'price': self.price,
            'status': self.status,
            'image': self.image,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Sale(db.Model):
    """销售记录模型"""
    __tablename__ = 'sales'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    car_id = db.Column(db.String(36), db.ForeignKey('cars.id'), nullable=False)
    salesperson_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    sale_price = db.Column(db.String(20), nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'car_id': self.car_id,
            'car_info': f"{self.car.brand} {self.car.model}" if self.car else '',
            'salesperson_id': self.salesperson_id,
            'salesperson_name': self.salesperson.full_name if self.salesperson else '',
            'sale_price': self.sale_price,
            'sale_date': self.sale_date.isoformat() if self.sale_date else None
        }

class Session(db.Model):
    """会话模型"""
    __tablename__ = 'sessions'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    expiry = db.Column(db.DateTime, nullable=False)
    
    def is_valid(self):
        """检查会话是否有效"""
        return datetime.now() < self.expiry
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else '',
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expiry': self.expiry.isoformat() if self.expiry else None
        }

class ContactMessage(db.Model):
    """联系消息模型"""
    __tablename__ = 'contact_messages'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(200))
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'subject': self.subject,
            'message': self.message,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

class PaymentRecord(db.Model):
    """支付记录模型"""
    __tablename__ = 'payment_records'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    sale_id = db.Column(db.String(36), db.ForeignKey('sales.id'), nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)  # alipay, wechat, credit_card
    payment_amount = db.Column(db.String(20), nullable=False)
    payment_status = db.Column(db.String(20), default='pending')  # pending, completed, failed
    payment_time = db.Column(db.DateTime)
    transaction_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关系
    sale = db.relationship('Sale', backref='payment_record', uselist=False)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'sale_id': self.sale_id,
            'payment_method': self.payment_method,
            'payment_amount': self.payment_amount,
            'payment_status': self.payment_status,
            'payment_time': self.payment_time.isoformat() if self.payment_time else None,
            'transaction_id': self.transaction_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class LogisticsInfo(db.Model):
    """物流信息模型"""
    __tablename__ = 'logistics_info'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    sale_id = db.Column(db.String(36), db.ForeignKey('sales.id'), nullable=False)
    shipping_address = db.Column(db.String(200), default='浙江工商大学')  # 固定发货地点
    status = db.Column(db.String(20), default='pending_shipment')  # pending_shipment, shipped
    tracking_number = db.Column(db.String(50))
    estimated_delivery = db.Column(db.DateTime)
    actual_delivery = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    sale = db.relationship('Sale', backref='logistics_info', uselist=False)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'sale_id': self.sale_id,
            'shipping_address': self.shipping_address,
            'status': self.status,
            'tracking_number': self.tracking_number,
            'estimated_delivery': self.estimated_delivery.isoformat() if self.estimated_delivery else None,
            'actual_delivery': self.actual_delivery.isoformat() if self.actual_delivery else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class BrandStory(db.Model):
    """品牌故事模型"""
    __tablename__ = 'brand_stories'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), nullable=False)
    publish_date = db.Column(db.DateTime, default=datetime.now)
    image = db.Column(db.String(255))  # 可选图片
    is_active = db.Column(db.Boolean, default=True)  # 管理员可启用/禁用
    like_count = db.Column(db.Integer, default=0)  # 点赞数缓存
    collection_count = db.Column(db.Integer, default=0)  # 收藏数缓存
    
    # 关系
    likes = db.relationship('StoryLike', backref='story', lazy='dynamic', cascade='all, delete-orphan')
    collections = db.relationship('StoryCollection', backref='story', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'author': self.author,
            'publish_date': self.publish_date.isoformat() if self.publish_date else None,
            'image': self.image,
            'is_active': self.is_active,
            'like_count': self.like_count,
            'collection_count': self.collection_count
        }

class StoryLike(db.Model):
    """故事点赞模型"""
    __tablename__ = 'story_likes'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    story_id = db.Column(db.String(36), db.ForeignKey('brand_stories.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关系
    user = db.relationship('User', backref=db.backref('story_likes', lazy='dynamic'))
    
    # 唯一约束，防止重复点赞
    __table_args__ = (db.UniqueConstraint('user_id', 'story_id', name='_user_story_like_uc'),)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'story_id': self.story_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class StoryCollection(db.Model):
    """故事收藏模型"""
    __tablename__ = 'story_collections'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    story_id = db.Column(db.String(36), db.ForeignKey('brand_stories.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关系
    user = db.relationship('User', backref=db.backref('story_collections', lazy='dynamic'))
    
    # 唯一约束，防止重复收藏
    __table_args__ = (db.UniqueConstraint('user_id', 'story_id', name='_user_story_collection_uc'),)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'story_id': self.story_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

