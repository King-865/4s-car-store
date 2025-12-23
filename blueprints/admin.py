from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from utils.helpers import get_current_user
from models import db, Car, Sale, ContactMessage, PaymentRecord, LogisticsInfo, BrandStory
import os
from werkzeug.utils import secure_filename
from flask import current_app
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)

# 确保静态文件夹存在
UPLOAD_FOLDER = os.path.join('static', 'images')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def is_admin(user):
    """检查用户是否为管理员"""
    return user and user.get('role') == 'manager'

def admin_required(f):
    """管理员权限控制装饰器"""
    def decorated_function(*args, **kwargs):
        session_id = request.cookies.get('session_id')
        user = get_current_user(session_id)
        if not is_admin(user):
            flash('您没有权限访问此页面，需要管理员权限。', 'error')
            return redirect(url_for('cars.cars'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin_bp.route('/admin')
@admin_required
def admin_default():
    """管理员默认页面 - 展示车辆数据"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    # 获取查询参数
    search_term = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    # 构建查询
    query = Car.query
    
    if search_term:
        query = query.filter(
            (Car.brand.contains(search_term)) |
            (Car.model.contains(search_term))
        )
    
    if status_filter:
        query = query.filter(Car.status == status_filter)
    
    cars = query.all()
    cars_list = [car.to_dict() for car in cars]

    return render_template('admin/cars.html',
                           logged_in=True,
                           user=user,
                           cars=cars_list,
                           search_term=search_term,
                           status_filter=status_filter)

@admin_bp.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """管理员仪表盘"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    # 获取所有车辆
    cars = Car.query.all()
    cars_list = [car.to_dict() for car in cars]
    
    # 计算销售统计
    total_sales = Sale.query.count()
    total_revenue = sum(int(sale.sale_price.replace(',', '')) for sale in Sale.query.all())
    
    # 本月销售
    this_month = datetime.now().month
    this_year = datetime.now().year
    monthly_sales = Sale.query.filter(
        db.extract('month', Sale.sale_date) == this_month,
        db.extract('year', Sale.sale_date) == this_year
    ).count()
    monthly_revenue = sum(int(sale.sale_price.replace(',', '')) for sale in Sale.query.filter(
        db.extract('month', Sale.sale_date) == this_month,
        db.extract('year', Sale.sale_date) == this_year
    ).all())
    
    # 最近销售记录
    recent_sales = Sale.query.order_by(Sale.sale_date.desc()).limit(5).all()
    recent_sales_list = [sale.to_dict() for sale in recent_sales]
    
    # 用户反馈
    total_feedback = ContactMessage.query.count()
    recent_feedback = ContactMessage.query.order_by(ContactMessage.timestamp.desc()).limit(3).all()
    recent_feedback_list = [feedback.to_dict() for feedback in recent_feedback]
    
    # 车辆状态统计
    available_cars = Car.query.filter_by(status='available').count()
    sold_cars = Car.query.filter_by(status='sold').count()
    unavailable_cars = Car.query.filter_by(status='unavailable').count()

    return render_template('admin/dashboard.html',
                           logged_in=True,
                           user=user,
                           cars=cars_list,
                           total_sales=total_sales,
                           total_revenue=total_revenue,
                           monthly_sales=monthly_sales,
                           monthly_revenue=monthly_revenue,
                           recent_sales=recent_sales_list,
                           total_feedback=total_feedback,
                           recent_feedback=recent_feedback_list,
                           available_cars=available_cars,
                           sold_cars=sold_cars,
                           unavailable_cars=unavailable_cars)

@admin_bp.route('/admin/cars')
@admin_required
def admin_cars():
    """管理员车辆管理页面"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    # 获取查询参数
    search_term = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    # 构建查询
    query = Car.query
    
    if search_term:
        query = query.filter(
            (Car.brand.contains(search_term)) |
            (Car.model.contains(search_term))
        )
    
    if status_filter:
        query = query.filter(Car.status == status_filter)
    
    cars = query.all()
    cars_list = [car.to_dict() for car in cars]

    return render_template('admin/cars.html',
                           logged_in=True,
                           user=user,
                           cars=cars_list,
                           search_term=search_term,
                           status_filter=status_filter)

@admin_bp.route('/admin/car/add', methods=['GET', 'POST'])
@admin_required
def add_car():
    """添加新车辆"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    if request.method == 'POST':
        # 获取表单数据
        brand = request.form.get('brand')
        model = request.form.get('model')
        year = request.form.get('year')
        color = request.form.get('color')
        price = request.form.get('price')
        status = request.form.get('status', 'available')
        
        # 处理文件上传
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # 确保上传目录存在
                if not os.path.exists(UPLOAD_FOLDER):
                    os.makedirs(UPLOAD_FOLDER)
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(file_path)
                # 保存相对路径到数据库
                image_path = f'/static/images/{filename}'

        # 创建新车
        new_car = Car(
            brand=brand,
            model=model,
            year=year,
            color=color,
            price=price,
            status=status,
            image=image_path
        )
        
        db.session.add(new_car)
        db.session.commit()
        
        return redirect(url_for('admin.admin_cars'))
    
    return render_template('admin/add_car.html',
                          logged_in=True,
                          user=user)

@admin_bp.route('/admin/car/<car_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_car(car_id):
    """编辑车辆信息"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    car = Car.query.get(car_id)
    if not car:
        return redirect(url_for('admin.admin_cars'))

    if request.method == 'POST':
        # 更新车辆信息
        car.brand = request.form.get('brand')
        car.model = request.form.get('model')
        car.year = request.form.get('year')
        car.color = request.form.get('color')
        car.price = request.form.get('price')
        
        # 处理文件上传（如果有新文件）
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                if not os.path.exists(UPLOAD_FOLDER):
                    os.makedirs(UPLOAD_FOLDER)
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(file_path)
                # 删除旧图片（如果存在）
                if car.image and car.image.startswith('/static/images/'):
                    old_image_path = os.path.join('static', 'images', os.path.basename(car.image))
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)
                # 更新图片路径
                car.image = f'/static/images/{filename}'
        
        db.session.commit()
        
        return redirect(url_for('admin.admin_cars'))
    
    return render_template('admin/edit_car.html',
                          logged_in=True,
                          user=user,
                          car=car.to_dict())

@admin_bp.route('/admin/car/<car_id>/toggle_status', methods=['POST'])
@admin_required
def toggle_car_status(car_id):
    """切换车辆状态（上架/下架）"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    car = Car.query.get(car_id)
    if not car:
        return jsonify({'success': False, 'message': '车辆不存在'})

    # 切换状态
    if car.status == 'available':
        car.status = 'unavailable'
    elif car.status == 'unavailable':
        car.status = 'available'
    else:
        # 对于已售出的车辆，不允许切换状态
        return jsonify({'success': False, 'message': '已售出的车辆无法修改状态'})
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': '状态更新成功', 'new_status': car.status})

@admin_bp.route('/admin/car/<car_id>/delete', methods=['POST'])
@admin_required
def delete_car(car_id):
    """删除车辆"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    car = Car.query.get(car_id)
    if not car:
        return jsonify({'success': False, 'message': '车辆不存在'})

    # 删除相关图片
    if car.image and car.image.startswith('/static/images/'):
        image_path = os.path.join('static', 'images', os.path.basename(car.image))
        if os.path.exists(image_path):
            os.remove(image_path)
    
    # 删除车辆记录
    db.session.delete(car)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '车辆删除成功'})

@admin_bp.route('/admin/sales')
@admin_required
def admin_sales():
    """查看所有销售记录"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    # 获取所有销售记录
    sales = Sale.query.order_by(Sale.sale_date.desc()).all()
    
    return render_template('admin/sales.html',
                           logged_in=True,
                           user=user,
                           sales=sales)

@admin_bp.route('/admin/logistics')
@admin_required
def admin_logistics():
    """查看和管理物流信息"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    # 获取所有物流信息
    logistics_list = LogisticsInfo.query.order_by(LogisticsInfo.updated_at.desc()).all()
    
    return render_template('admin/logistics.html',
                           logged_in=True,
                           user=user,
                           logistics_list=logistics_list)

@admin_bp.route('/admin/logistics/<logistics_id>/update', methods=['POST'])
@admin_required
def update_logistics(logistics_id):
    """更新物流状态"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    logistics = LogisticsInfo.query.get(logistics_id)
    if not logistics:
        return jsonify({'success': False, 'message': '物流信息不存在'})
    
    # 获取新状态
    new_status = request.form.get('status')
    if new_status not in ['pending_shipment', 'shipped']:
        return jsonify({'success': False, 'message': '无效的状态'})
    
    logistics.status = new_status
    
    # 如果状态变为已出货，生成物流单号
    if new_status == 'shipped' and not logistics.tracking_number:
        logistics.tracking_number = f'LOG-{datetime.now().strftime("%Y%m%d%H%M%S")}-{logistics_id[:8]}'
    
    logistics.updated_at = datetime.now()
    db.session.commit()
    
    return jsonify({'success': True, 'message': '物流状态更新成功', 'new_status': new_status})

@admin_bp.route('/admin/contacts')
@admin_required
def admin_contacts():
    """查看用户联系信息"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    # 获取所有用户联系信息
    contacts = ContactMessage.query.order_by(ContactMessage.timestamp.desc()).all()
    contacts_list = [contact.to_dict() for contact in contacts]
    
    return render_template('admin/contacts.html',
                           logged_in=True,
                           user=user,
                           contacts=contacts_list)

# ========== 品牌故事管理 ==========
@admin_bp.route('/admin/stories')
@admin_required
def admin_stories():
    """品牌故事管理页面"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    # 获取所有品牌故事
    stories = BrandStory.query.order_by(BrandStory.publish_date.desc()).all()
    
    return render_template('admin/stories.html',
                           logged_in=True,
                           user=user,
                           stories=stories)

@admin_bp.route('/admin/story/add', methods=['GET', 'POST'])
@admin_required
def add_story():
    """添加新品牌故事"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    if request.method == 'POST':
        # 获取表单数据
        title = request.form.get('title')
        content = request.form.get('content')
        author = request.form.get('author', '管理员')
        is_active = request.form.get('is_active', 'true') == 'true'
        
        # 创建新故事
        new_story = BrandStory(
            title=title,
            content=content,
            author=author,
            is_active=is_active
        )
        
        db.session.add(new_story)
        db.session.commit()
        
        return redirect(url_for('admin.admin_stories'))
    
    return render_template('admin/add_story.html',
                           logged_in=True,
                           user=user)

@admin_bp.route('/admin/story/<story_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_story(story_id):
    """编辑品牌故事"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    story = BrandStory.query.get(story_id)
    if not story:
        return redirect(url_for('admin.admin_stories'))
    
    if request.method == 'POST':
        # 更新故事信息
        story.title = request.form.get('title')
        story.content = request.form.get('content')
        story.author = request.form.get('author')
        story.is_active = request.form.get('is_active', 'true') == 'true'
        
        db.session.commit()
        
        return redirect(url_for('admin.admin_stories'))
    
    return render_template('admin/edit_story.html',
                           logged_in=True,
                           user=user,
                           story=story.to_dict())

@admin_bp.route('/admin/story/<story_id>/toggle_status', methods=['POST'])
@admin_required
def toggle_story_status(story_id):
    """启用/禁用品牌故事"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    story = BrandStory.query.get(story_id)
    if not story:
        return jsonify({'success': False, 'message': '故事不存在'})
    
    # 切换状态
    story.is_active = not story.is_active
    db.session.commit()
    
    return jsonify({'success': True, 'message': '状态更新成功', 'new_status': story.is_active})

@admin_bp.route('/admin/story/<story_id>/delete', methods=['POST'])
@admin_required
def delete_story(story_id):
    """删除品牌故事"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    story = BrandStory.query.get(story_id)
    if not story:
        return jsonify({'success': False, 'message': '故事不存在'})
    
    # 删除故事
    db.session.delete(story)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '故事删除成功'})

