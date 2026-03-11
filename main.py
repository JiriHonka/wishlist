import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'


def load_data():
    path = os.path.join(os.path.dirname(__file__), 'wishes_data', 'demo.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                return [data]
            return data
    except FileNotFoundError:
        return []
    except Exception:
        return []


@app.route('/')
def home():
    items = load_data()
    return render_template('home.html', items=items)


@app.route('/add-item')
def add_item_page():
    return render_template('add_item.html')


@app.route('/add', methods=['POST'])
def add_item():
    data = load_data()
    # collect form fields
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    category = request.form.get('category', '').strip()
    status = request.form.get('status', '').strip() or 'open'
    priority = request.form.get('priority', '').strip()
    image_url = request.form.get('image_url', '').strip()
    link_url = request.form.get('link_url', '').strip()
    timeframe = request.form.get('timeframe', '').strip()
    date_added = request.form.get('date_added', '').strip() or datetime.now().isoformat()

    # determine new id
    try:
        max_id = max((int(item.get('id', 0)) for item in data), default=0)
    except Exception:
        max_id = 0
    new_id = max_id + 1

    try:
        priority_val = int(priority) if priority else None
    except ValueError:
        priority_val = None

    new_item = {
        'id': new_id,
        'title': title,
        'description': description,
        'category': category,
        'status': status,
        'priority': priority_val,
        'image_url': image_url,
        'link_url': link_url,
        'timeframe': timeframe,
        'date_added': datetime.now().isoformat()
    }

    data.append(new_item)

    # save back to demo.json
    path = os.path.join(os.path.dirname(__file__), 'wishes_data', 'demo.json')
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        flash(f'Item "{title}" was added successfully!', 'success')
    except Exception as e:
        flash(f'Error saving item: {str(e)}', 'error')

    return redirect(url_for('home'))


@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
def edit_item(item_id):
    data = load_data()
    item = next((i for i in data if i.get('id') == item_id), None)
    if not item:
        flash('Item not found.', 'error')
        return redirect(url_for('home'))

    if request.method == 'POST':
        # collect form fields
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '').strip()
        status = request.form.get('status', '').strip() or 'open'
        priority = request.form.get('priority', '').strip()
        image_url = request.form.get('image_url', '').strip()
        link_url = request.form.get('link_url', '').strip()
        timeframe = request.form.get('timeframe', '').strip()
        date_added = request.form.get('date_added', '').strip() or item.get('date_added', datetime.now().isoformat())

        try:
            priority_val = int(priority) if priority else None
        except ValueError:
            priority_val = None

        # update item
        item.update({
            'title': title,
            'description': description,
            'category': category,
            'status': status,
            'priority': priority_val,
            'image_url': image_url,
            'link_url': link_url,
            'timeframe': timeframe,
            'date_added': date_added
        })

        # save back to demo.json
        path = os.path.join(os.path.dirname(__file__), 'wishes_data', 'demo.json')
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            flash(f'Item "{title}" was updated successfully!', 'success')
        except Exception as e:
            flash(f'Error saving item: {str(e)}', 'error')

        return redirect(url_for('home'))

    return render_template('edit_item.html', item=item)


if __name__ == '__main__':
    app.run(debug=True)