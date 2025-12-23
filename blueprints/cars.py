from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from utils.helpers import get_current_user
from models import db, Car, Sale

cars_bp = Blueprint('cars', __name__)

@cars_bp.route('/cars')
def cars():
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    if not user:
        return redirect(url_for('auth.login'))

    # 查询所有可用车辆
    available_cars = Car.query.filter_by(status='available').all()
    cars_list = [car.to_dict() for car in available_cars]

    return render_template('cars.html',
                           logged_in=True,
                           user=user,
                           cars=cars_list)

@cars_bp.route('/api/car/<car_id>/sell', methods=['POST'])
def sell_car(car_id):
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    if not user:
        return jsonify({'success': False, 'message': '请先登录'})

    car = Car.query.get(car_id)
    if not car:
        return jsonify({'success': False, 'message': '车辆不存在'})

    if car.status != 'available':
        return jsonify({'success': False, 'message': '车辆已售出'})

    # 更新车辆状态
    car.status = 'sold'
    
    # 创建销售记录
    sale = Sale(
        car_id=car_id,
        salesperson_id=user['id'],
        sale_price=car.price
    )
    
    db.session.add(sale)
    db.session.commit()

    return jsonify({'success': True, 'message': '销售成功'})