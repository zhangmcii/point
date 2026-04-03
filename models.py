from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    user_type = db.Column(db.String(20))  # GUEST / FREE / VIP
    status = db.Column(db.Integer, default=1)


class PointAccount(db.Model):
    __tablename__ = "point_account"
    user_id = db.Column(db.Integer, primary_key=True)
    balance = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)


class PointLog(db.Model):
    __tablename__ = "point_log"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    action_type = db.Column(db.String(50))
    change = db.Column(db.Integer)
    biz_id = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ActionLog(db.Model):
    __tablename__ = "action_log"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    action_type = db.Column(db.String(50))
    biz_id = db.Column(db.String(50))
    extra = db.Column(db.String(255))  # 存储额外信息（如评论内容）
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class PointRule(db.Model):
    __tablename__ = "point_rule"
    id = db.Column(db.Integer, primary_key=True)
    action_type = db.Column(db.String(50))
    user_type = db.Column(db.String(20))
    point = db.Column(db.Integer)
    daily_limit = db.Column(db.Integer)
    status = db.Column(db.Integer, default=1)