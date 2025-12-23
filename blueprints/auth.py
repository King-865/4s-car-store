from flask import Blueprint, render_template, request, redirect, url_for, make_response, jsonify
from utils.helpers import (
    hash_password, create_session, 
    validate_session, delete_session, get_current_user
)
from models import db, User

import uuid 
from datetime import datetime  

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    session_id = request.cookies.get('session_id')
    if validate_session(session_id):
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember_me = request.form.get('remember_me') == 'on'

        if not username or not password:
            return render_template('login.html', error='用户名和密码不能为空')

        user = User.query.filter_by(username=username).first()
        
        if not user or not user.check_password(password):
            return render_template('login.html', error='用户名或密码错误')

        session_id = create_session(user.id)
        # 根据用户角色决定重定向页面
        if user.role == 'manager':
            response = make_response(redirect(url_for('admin.admin_default')))
        else:
            response = make_response(redirect(url_for('main.index')))

        if remember_me:
            response.set_cookie('session_id', session_id, max_age=30 * 24 * 3600)
        else:
            response.set_cookie('session_id', session_id, max_age=2 * 3600)

        return response

    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        full_name = request.form.get('full_name')

        if not username or not password:
            return render_template('register.html', error='用户名和密码不能为空')

        if password != confirm_password:
            return render_template('register.html', error='两次输入的密码不一致')

        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            return render_template('register.html', error='用户名已存在')

        # 创建新用户
        user = User(
            username=username,
            password_hash=hash_password(password),
            full_name=full_name,
            role='sales'
        )
        
        db.session.add(user)
        db.session.commit()
        
        session_id = create_session(user.id)
        response = make_response(redirect(url_for('main.index')))
        response.set_cookie('session_id', session_id, max_age=2 * 3600)
        return response

    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    session_id = request.cookies.get('session_id')
    if session_id:
        delete_session(session_id)

    response = make_response(redirect(url_for('main.index')))
    response.set_cookie('session_id', '', expires=0)
    return response