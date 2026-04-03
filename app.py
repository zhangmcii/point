from flask import Flask, request, jsonify
from models import db, User, PointRule
from service import PointService
import config

app = Flask(__name__)
app.config.from_object(config)
db.init_app(app)


@app.route("/init", methods=["POST"])
def init_data():
    users = [
        User(id=1, user_type="GUEST"),
        User(id=2, user_type="FREE"),
        User(id=3, user_type="VIP"),
    ]

    rules = [
        # 阅读
        PointRule(action_type="READ", user_type="GUEST", point=0, daily_limit=0),
        PointRule(action_type="READ", user_type="FREE", point=1, daily_limit=50),
        PointRule(action_type="READ", user_type="VIP", point=2, daily_limit=150),

        # 签到
        PointRule(action_type="SIGN", user_type="FREE", point=5, daily_limit=1),
        PointRule(action_type="SIGN", user_type="VIP", point=10, daily_limit=1),

        # 评论
        PointRule(action_type="COMMENT", user_type="FREE", point=2, daily_limit=20),
        PointRule(action_type="COMMENT", user_type="VIP", point=3, daily_limit=20),

        # 解锁
        PointRule(action_type="UNLOCK", user_type="FREE", point=-10),
        PointRule(action_type="UNLOCK", user_type="VIP", point=-7),
    ]

    for u in users:
        db.session.add(u)

    for r in rules:
        db.session.add(r)

    db.session.commit()
    return jsonify({"msg": "init success"})


@app.route("/action", methods=["POST"])
def action():
    data = request.json
    result = PointService.handle_action(
        user_id=data["user_id"],
        action_type=data["action_type"],
        biz_id=data.get("biz_id"),
        extra=data.get("extra")
    )
    return jsonify(result)


@app.route("/balance/<int:user_id>")
def balance(user_id):
    from models import PointAccount
    acc = PointAccount.query.get(user_id)
    return jsonify({"balance": acc.balance if acc else 0})


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)