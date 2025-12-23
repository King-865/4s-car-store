import hashlib
import uuid
from datetime import datetime, timedelta
from flask import current_app
from models import db, User, Car, Sale, Session, ContactMessage, BrandStory

def hash_password(password):
    """密码哈希加密"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_session(user_id):
    """创建用户会话"""
    session_id = str(uuid.uuid4())
    expiry = datetime.now() + timedelta(hours=2)
    
    session = Session(
        id=session_id,
        user_id=user_id,
        expiry=expiry
    )
    
    db.session.add(session)
    db.session.commit()
    return session_id

def validate_session(session_id):
    """验证会话有效性"""
    if not session_id:
        return None
    
    session = Session.query.get(session_id)
    if not session:
        return None
    
    if not session.is_valid():
        delete_session(session_id)
        return None
    
    return session.user_id

def delete_session(session_id):
    """删除会话"""
    session = Session.query.get(session_id)
    if session:
        db.session.delete(session)
        db.session.commit()

def get_current_user(session_id):
    """获取当前登录用户信息"""
    if not session_id:
        return None
    
    user_id = validate_session(session_id)
    if not user_id:
        return None
    
    user = User.query.get(user_id)
    if user:
        return user.to_dict()
    return None

def init_sample_data():
    """初始化示例数据"""
    # 检查是否已有用户
    if User.query.count() == 0:
        admin = User(
            username='admin',
            password_hash=hash_password('admin123'),
            full_name='系统管理员',
            role='manager'
        )
        db.session.add(admin)
        db.session.commit()
        print("已创建默认管理员账户: admin / admin123")
    
    # 检查是否已有车辆
    if Car.query.count() == 0:
        sample_cars = [
            Car(
                brand='宝马',
                model='X5',
                year='2024',
                color='白色',
                price='850000',
                status='available',
                image='/static/images/bmw-x5.jpg'
            ),
            Car(
                brand='奥迪',
                model='A6L',
                year='2024',
                color='黑色',
                price='450000',
                status='available',
                image='/static/images/audi-a6.jpg'
            ),
            Car(
                brand='奔驰',
                model='E300L',
                year='2024',
                color='银色',
                price='520000',
                status='available',
                image='/static/images/benz-e300.jpg'
            )
        ]
        for car in sample_cars:
            db.session.add(car)
        db.session.commit()
        print("已初始化示例车辆数据")
    
    # 检查是否已有品牌故事
    if BrandStory.query.count() == 0:
        sample_stories = [
            BrandStory(
                title='品牌创立的初心',
                content='我们的品牌始于1985年，创始人怀揣着为中国消费者提供高品质汽车的梦想，从一家小型维修店起步，历经30多年的发展，成为如今的知名汽车品牌。我们始终坚持"品质第一，客户至上"的理念，不断创新和超越。',
                author='品牌创始人',
                is_active=True
            ),
            BrandStory(
                title='第一辆量产车的诞生',
                content='1992年，我们的第一辆量产车下线，这是品牌发展史上的重要里程碑。这辆车凝聚了数百名工程师的心血，经过无数次的测试和改进，终于呈现在消费者面前。它不仅代表着我们的技术实力，更承载着我们对未来的期望。',
                author='技术总监',
                is_active=True
            ),
            BrandStory(
                title='绿色环保的承诺',
                content='从2010年开始，我们将环保理念融入产品设计和生产的每一个环节。我们投资数亿元建设了国内领先的新能源汽车研发中心，致力于开发零排放的纯电动汽车。目前，我们的新能源车型已经覆盖了多个细分市场，赢得了广泛的认可。',
                author='环保部门负责人',
                is_active=True
            ),
            BrandStory(
                title='用户至上的服务理念',
                content='我们始终将用户的需求放在首位，建立了完善的服务体系。从售前咨询到售后服务，从定期保养到紧急救援，我们为用户提供全方位的支持。多年来，我们的服务满意度一直位居行业前列，这是对我们努力的最好肯定。',
                author='服务总监',
                is_active=True
            ),
            BrandStory(
                title='科技创新的引领者',
                content='作为行业的领军企业，我们始终走在科技创新的前沿。我们与多所知名高校和科研机构建立了合作关系，共同开展前瞻性技术研究。近年来，我们在自动驾驶、车联网、人工智能等领域取得了一系列突破，为用户带来了更智能、更安全的驾驶体验。',
                author='研发中心主任',
                is_active=True
            ),
            BrandStory(
                title='公益事业的践行者',
                content='我们积极参与各种公益活动，回馈社会。多年来，我们先后捐赠了数百辆汽车用于教育、医疗、扶贫等领域，累计捐款超过亿元。我们还发起了"绿色出行"倡议，鼓励更多人选择环保的出行方式。',
                author='企业社会责任部',
                is_active=True
            ),
            BrandStory(
                title='全球化战略的布局',
                content='从2005年开始，我们启动了全球化战略，积极拓展海外市场。目前，我们的产品已经出口到全球50多个国家和地区，在多个国家建立了生产基地和销售网络。我们致力于成为具有国际影响力的中国汽车品牌。',
                author='国际业务部经理',
                is_active=True
            ),
            BrandStory(
                title='员工是企业最大的财富',
                content='我们始终重视员工的成长和发展，为员工提供广阔的发展空间和完善的福利保障。我们建立了系统的培训体系，鼓励员工不断学习和提升。我们相信，只有员工满意，才能为用户提供更好的产品和服务。',
                author='人力资源总监',
                is_active=True
            ),
            BrandStory(
                title='安全性能的执着追求',
                content='安全是我们产品的核心竞争力之一。我们投入大量资源用于安全技术的研发，所有车型都经过严格的碰撞测试和安全评估。我们的产品在国内外各种安全测试中屡获佳绩，为用户的出行安全提供了坚实的保障。',
                author='安全技术专家',
                is_active=True
            ),
            BrandStory(
                title='未来出行的美好愿景',
                content='展望未来，我们将继续致力于为用户提供更智能、更环保、更安全的出行解决方案。我们相信，随着技术的不断进步，汽车将不仅仅是一种交通工具，更是人们生活的伙伴。我们将与用户一起，共同创造美好的未来。',
                author='CEO',
                is_active=True
            )
        ]
        for story in sample_stories:
            db.session.add(story)
        db.session.commit()
        print("已初始化示例品牌故事数据")