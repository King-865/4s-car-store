from flask import Flask
from blueprints.auth import auth_bp
from blueprints.main import main_bp
from blueprints.cars import cars_bp
from blueprints.user import user_bp
from blueprints.admin import admin_bp
from utils.helpers import init_sample_data
from models import db

app = Flask(__name__)
app.secret_key = '4s_store_cookie_demo_2024'

# 配置数据库
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///4s_store.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db.init_app(app)

# 创建数据库表并初始化数据
with app.app_context():
    db.create_all()
    # 初始化数据（需要在应用上下文中执行）
    init_sample_data()

# 注册蓝图
app.register_blueprint(auth_bp)
app.register_blueprint(main_bp)
app.register_blueprint(cars_bp)
app.register_blueprint(user_bp)
app.register_blueprint(admin_bp)

if __name__ == '__main__':
    app.run(debug=True, port=5000)