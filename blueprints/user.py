from flask import Blueprint, render_template, request, redirect, url_for
from utils.helpers import get_current_user
from models import Sale, StoryLike, StoryCollection, BrandStory

user_bp = Blueprint('user', __name__)

@user_bp.route('/profile')
def profile():
    session_id = request.cookies.get('session_id')
    user = get_current_user(session_id)

    if not user:
        return redirect(url_for('auth.login'))

    # 查询当前用户的销售记录
    user_sales = Sale.query.filter_by(salesperson_id=user['id']).all()
    sales_list = [sale.to_dict() for sale in user_sales]
    
    # 查询用户点赞的故事
    liked_stories = BrandStory.query.join(StoryLike).filter(
        StoryLike.user_id == user['id'],
        BrandStory.is_active == True
    ).order_by(StoryLike.created_at.desc()).all()
    liked_stories_list = [story.to_dict() for story in liked_stories]
    
    # 查询用户收藏的故事
    collected_stories = BrandStory.query.join(StoryCollection).filter(
        StoryCollection.user_id == user['id'],
        BrandStory.is_active == True
    ).order_by(StoryCollection.created_at.desc()).all()
    collected_stories_list = [story.to_dict() for story in collected_stories]

    return render_template('profile.html',
                           logged_in=True,
                           user=user,
                           sales=sales_list,
                           liked_stories=liked_stories_list,
                           collected_stories=collected_stories_list)