from models import db, User, PointAccount, PointLog, ActionLog, PointRule
from sqlalchemy import func
from datetime import date


class PointService:

    @staticmethod
    def handle_action(user_id, action_type, biz_id, extra=None):
        # 1. 用户校验
        user = User.query.get(user_id)
        if not user:
            return {"error": "USER_NOT_FOUND"}

        if user.status != 1:
            return {"error": "USER_INVALID"}

        # 2. 权限控制（GUEST限制）
        if user.user_type == "GUEST" and action_type not in ["READ"]:
            return {"error": "NO_PERMISSION"}

        # 3. 获取规则
        rule = PointRule.query.filter_by(
            action_type=action_type,
            user_type=user.user_type,
            status=1
        ).first()

        if not rule:
            return {"error": "RULE_NOT_FOUND"}

        # 4. 去重校验
        if PointService._is_duplicate(user_id, action_type, biz_id):
            return {"msg": "DUPLICATE"}

        # 5. 行为有效性校验
        valid = PointService._validate_action(action_type, extra)
        if not valid:
            return {"msg": "INVALID_ACTION"}

        # 6. 每日限制
        if rule.daily_limit:
            count = db.session.query(func.count(ActionLog.id)).filter(
                ActionLog.user_id == user_id,
                ActionLog.action_type == action_type,
                func.date(ActionLog.created_at) == date.today()
            ).scalar()

            if count >= rule.daily_limit:
                return {"msg": "LIMIT_REACHED"}

        # 7. 获取账户
        account = PointAccount.query.get(user_id)
        if not account:
            account = PointAccount(user_id=user_id, balance=0)
            db.session.add(account)

        # 8. 扣减校验
        if rule.point < 0 and account.balance < abs(rule.point):
            return {"error": "INSUFFICIENT_POINTS"}

        # 9. 更新积分
        account.balance += rule.point

        # 10. 写流水
        db.session.add(PointLog(
            user_id=user_id,
            action_type=action_type,
            change=rule.point,
            biz_id=biz_id
        ))

        # 11. 写行为日志
        db.session.add(ActionLog(
            user_id=user_id,
            action_type=action_type,
            biz_id=biz_id,
            extra=extra
        ))

        db.session.commit()

        return {"msg": "SUCCESS", "balance": account.balance}

    # ========================
    # 工具方法
    # ========================

    @staticmethod
    def _is_duplicate(user_id, action_type, biz_id):
        return ActionLog.query.filter_by(
            user_id=user_id,
            action_type=action_type,
            biz_id=biz_id
        ).first() is not None

    @staticmethod
    def _validate_action(action_type, extra):
        # 简化版校验逻辑
        if action_type == "COMMENT":
            if not extra or len(extra) < 10:
                return False

        if action_type == "READ":
            # 假设 extra = 阅读秒数
            if not extra or int(extra) < 30:
                return False

        return True