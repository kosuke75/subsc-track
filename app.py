from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import traceback

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///subscriptions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Subscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    cycle = db.Column(db.String(20), default='monthly')
    category = db.Column(db.String(50))
    next_billing_date = db.Column(db.Date) 

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    try:
        subs = Subscription.query.all()
        total_monthly = sum([s.price if s.cycle == 'monthly' else s.price // 12 for s in subs])
        return render_template('index.html', subs=subs, total_monthly=total_monthly)
    except Exception as e:
        return f"一覧表示エラー: {e}"

@app.route('/add', methods=['POST'])
def add_sub():
    try:
        name = request.form.get('name')
        price = request.form.get('price')
        cycle = request.form.get('cycle')
        category = request.form.get('category')
        billing_date_str = request.form.get('billing_date')
        billing_date = datetime.strptime(billing_date_str, '%Y-%m-%d').date()

        new_sub = Subscription(
            name=name,
            price=int(price),
            cycle=cycle,
            category=category,
            next_billing_date=billing_date
        )
        db.session.add(new_sub)
        db.session.commit()
        return redirect(url_for('index'))
    
    except Exception as e:
        print(traceback.format_exc())
        return f"追加エラーが発生しました: {e}<br>入力した日付を確認してください: {billing_date_str}", 400

@app.route('/delete/<int:id>')
def delete_sub(id):
    try:
        sub = Subscription.query.get(id)
        if sub:
            db.session.delete(sub)
            db.session.commit()
        return redirect(url_for('index'))
    except Exception as e:
        return f"削除エラー: {e}"

if __name__ == '__main__':
    app.run(debug=True, port=5000)