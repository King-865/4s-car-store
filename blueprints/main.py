from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from utils.helpers import get_current_user
from models import db, Car, Session, ContactMessage, Sale, PaymentRecord, LogisticsInfo, BrandStory, StoryLike, StoryCollection
from datetime import datetime, timedelta
import requests
import os

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    # 查询可用车辆，取前3个
    available_cars = Car.query.filter_by(status='available').limit(3).all()
    cars_list = [car.to_dict() for car in available_cars]

    return render_template('index.html',
                           logged_in=user is not None,
                           user=user,
                           cars=cars_list)

@main_bp.route('/about')
def about():
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    return render_template('about.html', logged_in=user is not None, user=user)

@main_bp.route('/contact')
def contact():
    return render_template('contact.html')

@main_bp.route('/submit_contact', methods=['POST'])
def submit_contact():
    contact_message = ContactMessage(
        name=request.form.get("name"),
        email=request.form.get("email"),
        subject=request.form.get("subject"),
        message=request.form.get("message")
    )
    
    db.session.add(contact_message)
    db.session.commit()

    return render_template('contact.html', success_message="留言已提交成功，我们会尽快与您联系！")

@main_bp.route('/cookie-info')
def cookie_info():
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    # 查询当前会话
    current_session = None
    if session_id:
        session_obj = Session.query.get(session_id)
        if session_obj:
            current_session = session_obj.to_dict()

    cookies_info = {
        'session_id': session_id,
        'session_data': current_session,
        'all_cookies': dict(request.cookies)
    }

    return render_template('cookie_info.html',
                           logged_in=user is not None,
                           user=user,
                           cookies_info=cookies_info)

@main_bp.route('/payment/<sale_id>')
def payment(sale_id):
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    if not user:
        return redirect(url_for('auth.login'))
    
    # 获取销售记录
    sale = Sale.query.get(sale_id)
    if not sale:
        return redirect(url_for('cars.cars'))
    
    # 检查是否已经支付
    payment_record = PaymentRecord.query.filter_by(sale_id=sale_id).first()
    if payment_record and payment_record.payment_status == 'completed':
        return redirect(url_for('main.payment_success', sale_id=sale_id))
    
    return render_template('payment.html',
                           logged_in=True,
                           user=user,
                           sale=sale.to_dict(),
                           car=sale.car.to_dict())

@main_bp.route('/process_payment/<sale_id>', methods=['POST'])
def process_payment(sale_id):
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    if not user:
        return redirect(url_for('auth.login'))
    
    # 获取销售记录
    sale = Sale.query.get(sale_id)
    if not sale:
        return redirect(url_for('cars.cars'))
    
    # 获取支付方式
    payment_method = request.form.get('payment_method', 'alipay')
    
    # 创建支付记录
    payment_record = PaymentRecord(
        sale_id=sale_id,
        payment_method=payment_method,
        payment_amount=sale.sale_price,
        payment_status='completed',  # 模拟支付成功
        payment_time=datetime.now(),
        transaction_id=f'TXN-{datetime.now().strftime("%Y%m%d%H%M%S")}-{sale_id[:8]}'
    )
    
    # 创建物流信息
    logistics_info = LogisticsInfo(
        sale_id=sale_id,
        shipping_address='浙江工商大学',
        status='pending_shipment',  # 默认为待出货
        estimated_delivery=datetime.now() + timedelta(days=3)  # 预计3天后送达
    )
    
    db.session.add(payment_record)
    db.session.add(logistics_info)
    db.session.commit()
    
    return redirect(url_for('main.payment_success', sale_id=sale_id))

@main_bp.route('/payment_success/<sale_id>')
def payment_success(sale_id):
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    if not user:
        return redirect(url_for('auth.login'))
    
    # 获取销售记录、支付记录和物流信息
    sale = Sale.query.get(sale_id)
    if not sale:
        return redirect(url_for('cars.cars'))
    
    payment_record = PaymentRecord.query.filter_by(sale_id=sale_id).first()
    logistics_info = LogisticsInfo.query.filter_by(sale_id=sale_id).first()
    
    return render_template('payment_success.html',
                           logged_in=True,
                           user=user,
                           sale=sale.to_dict(),
                           car=sale.car.to_dict(),
                           payment=payment_record.to_dict() if payment_record else None,
                           logistics=logistics_info.to_dict() if logistics_info else None)

@main_bp.route('/stories')
def stories():
    """品牌故事列表页面"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    # 获取所有活跃的品牌故事
    stories = BrandStory.query.filter_by(is_active=True).order_by(BrandStory.publish_date.desc()).all()
    stories_list = [story.to_dict() for story in stories]
    
    return render_template('stories.html',
                           logged_in=user is not None,
                           user=user,
                           stories=stories_list)

@main_bp.route('/story/<story_id>')
def story_detail(story_id):
    """品牌故事详情页面"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    # 获取故事详情
    story = BrandStory.query.get(story_id)
    if not story or not story.is_active:
        return redirect(url_for('main.stories'))
    
    # 检查用户是否已点赞和收藏
    has_liked = False
    has_collected = False
    
    if user:
        has_liked = StoryLike.query.filter_by(user_id=user['id'], story_id=story_id).first() is not None
        has_collected = StoryCollection.query.filter_by(user_id=user['id'], story_id=story_id).first() is not None
    
    # 获取相关推荐故事（简单实现：随机推荐3个不同的活跃故事）
    related_stories = BrandStory.query.filter(
        BrandStory.id != story_id,
        BrandStory.is_active == True
    ).order_by(db.func.random()).limit(3).all()
    related_stories_list = [s.to_dict() for s in related_stories]
    
    return render_template('story_detail.html',
                           logged_in=user is not None,
                           user=user,
                           story=story.to_dict(),
                           has_liked=has_liked,
                           has_collected=has_collected,
                           related_stories=related_stories_list)

@main_bp.route('/story/<story_id>/like', methods=['POST'])
def like_story(story_id):
    """点赞品牌故事"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    if not user:
        return jsonify({'success': False, 'message': '请先登录'})
    
    # 获取故事
    story = BrandStory.query.get(story_id)
    if not story or not story.is_active:
        return jsonify({'success': False, 'message': '故事不存在'})
    
    # 检查是否已经点赞
    existing_like = StoryLike.query.filter_by(user_id=user['id'], story_id=story_id).first()
    
    if existing_like:
        # 取消点赞
        db.session.delete(existing_like)
        story.like_count = max(0, story.like_count - 1)
        db.session.commit()
        return jsonify({'success': True, 'liked': False, 'like_count': story.like_count})
    else:
        # 添加点赞
        new_like = StoryLike(user_id=user['id'], story_id=story_id)
        db.session.add(new_like)
        story.like_count += 1
        db.session.commit()
        return jsonify({'success': True, 'liked': True, 'like_count': story.like_count})

@main_bp.route('/story/<story_id>/collect', methods=['POST'])
def collect_story(story_id):
    """收藏品牌故事"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    if not user:
        return jsonify({'success': False, 'message': '请先登录'})
    
    # 获取故事
    story = BrandStory.query.get(story_id)
    if not story or not story.is_active:
        return jsonify({'success': False, 'message': '故事不存在'})
    
    # 检查是否已经收藏
    existing_collection = StoryCollection.query.filter_by(user_id=user['id'], story_id=story_id).first()
    
    if existing_collection:
        # 取消收藏
        db.session.delete(existing_collection)
        story.collection_count = max(0, story.collection_count - 1)
        db.session.commit()
        return jsonify({'success': True, 'collected': False, 'collection_count': story.collection_count})
    else:
        # 添加收藏
        new_collection = StoryCollection(user_id=user['id'], story_id=story_id)
        db.session.add(new_collection)
        story.collection_count += 1
        db.session.commit()
        return jsonify({'success': True, 'collected': True, 'collection_count': story.collection_count})

@main_bp.route('/ai_assistant')
def ai_assistant():
    """AI智能助手页面"""
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)
    
    return render_template('ai_assistant.html',
                           logged_in=user is not None,
                           user=user)

@main_bp.route('/ask_ai', methods=['POST'])
def ask_ai():
    """处理AI智能助手查询"""
    user_input = request.form.get('user_input')
    if not user_input:
        return jsonify({'success': False, 'message': '请输入您的问题'})
    
    try:
        # 简单测试，直接返回响应
        return jsonify({'success': True, 'response': f"这是AI的回复：{user_input}"})
    except Exception as e:
        # 处理API调用错误，提供模拟响应
        print(f"API调用错误: {str(e)}")
        # 提供模拟响应以便用户可以正常使用功能
        mock_response = f"感谢您的提问！关于\"{user_input}\"的问题，我可以为您提供专业的建议。由于当前API服务暂时不可用，这是一条模拟响应。\n\n如果您需要了解更多关于选车、购车、保养或品牌方面的信息，请随时告诉我，我会尽力为您提供帮助。"
        return jsonify({'success': True, 'response': mock_response})

@main_bp.route('/hybridaction/zybTrackerStatisticsAction', methods=['GET', 'POST'])
def zyb_tracker():
    """处理hybridaction跟踪请求，避免404错误"""
    return jsonify({'success': True})

@main_bp.route('/main.7ee886d8.js', methods=['GET'])
def main_script():
    """处理main.7ee886d8.js请求，避免404错误"""
    return jsonify({'success': True})
