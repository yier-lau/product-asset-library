"""
产品资产库 Demo — Flask 主应用
"""
import os
import json
import uuid
import time
from flask import Flask, request, jsonify, render_template, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image

import config
import database as db

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER

# 确保上传目录存在
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename, allowed_set):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_set


def make_thumbnail(filepath, thumb_path, size=None):
    size = size or config.THUMBNAIL_SIZE
    try:
        img = Image.open(filepath)
        img.thumbnail(size)
        img.save(thumb_path)
        return True
    except Exception:
        return False


def get_product_asset_dir(product_id):
    d = os.path.join(config.UPLOAD_FOLDER, product_id)
    os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(d, 'images'), exist_ok=True)
    os.makedirs(os.path.join(d, 'videos'), exist_ok=True)
    return d


# ============================================================
#  页面路由
# ============================================================

@app.route('/')
def index():
    stats = {
        'product_count': db.get_product_count(),
        'category_count': len(db.get_all_categories()),
        'brand_count': len(db.get_all_brands()),
    }
    return render_template('index.html', stats=stats)


# --- 分类管理 ---

@app.route('/categories')
def categories_page():
    tree = db.get_category_tree()
    brands = db.get_all_brands()
    return render_template('categories.html', tree=tree, brands=brands)


@app.route('/categories/add', methods=['POST'])
def categories_add():
    code = request.form.get('code', '').strip()
    name = request.form.get('name', '').strip()
    parent_id = request.form.get('parent_id') or None
    info_fields = request.form.get('info_fields', '').strip()

    if not code or not name:
        return jsonify({'ok': False, 'error': '编码和名称不能为空'})

    ok, err = db.add_category(code, name, parent_id if parent_id else None, info_fields)
    if not ok:
        return jsonify({'ok': False, 'error': err})
    return jsonify({'ok': True})


@app.route('/categories/<int:cat_id>/edit', methods=['POST'])
def categories_edit(cat_id):
    name = request.form.get('name', '').strip()
    info_fields = request.form.get('info_fields', '').strip()
    db.update_category(cat_id, name=name or None, info_fields=info_fields or None)
    return jsonify({'ok': True})


@app.route('/categories/<int:cat_id>/delete', methods=['POST'])
def categories_delete(cat_id):
    db.delete_category(cat_id)
    return jsonify({'ok': True})


@app.route('/categories/tree')
def categories_tree_json():
    return jsonify(db.get_category_tree())


# --- 品牌管理 ---

@app.route('/brands/add', methods=['POST'])
def brands_add():
    name = request.form.get('name', '').strip()
    if not name:
        return jsonify({'ok': False, 'error': '品牌名不能为空'})
    ok, err = db.add_brand(name)
    if not ok:
        return jsonify({'ok': False, 'error': err})
    return jsonify({'ok': True})


# --- 产品管理 ---

@app.route('/products')
def products_page():
    cat_id = request.args.get('category_id', type=int)
    brand_id = request.args.get('brand_id', type=int)
    products = db.get_products(category_id=cat_id, brand_id=brand_id)
    categories = db.get_all_categories()
    brands = db.get_all_brands()
    return render_template('products.html',
                           products=products,
                           categories=categories,
                           brands=brands,
                           filter_cat=cat_id,
                           filter_brand=brand_id)


@app.route('/products/new', methods=['GET', 'POST'])
def product_new():
    if request.method == 'GET':
        categories = db.get_category_tree()
        brands = db.get_all_brands()
        return render_template('product_form.html',
                               product=None,
                               categories=categories,
                               brands=brands)

    # POST: 创建产品
    data = {
        'product_id': f"P{int(time.time() * 1000)}",
        'product_name': request.form.get('product_name', '').strip(),
        'brand_id': request.form.get('brand_id', type=int),
        'category_id': request.form.get('category_id', type=int),
        'variant_of': request.form.get('variant_of', '').strip(),
        'detail_intro': request.form.get('detail_intro', '').strip(),
        'status': request.form.get('status', 'published'),
        'variants': [v.strip() for v in request.form.get('variants', '').split('\n') if v.strip()],
        'tags': [t.strip() for t in request.form.get('tags', '').split(',') if t.strip()],
        'index_keywords': [k.strip() for k in request.form.get('index_keywords', '').split(',') if k.strip()],
        'images': [],
        'videos': [],
    }

    # 基本信息字段
    basic_info = {}
    for key in request.form:
        if key.startswith('info_'):
            basic_info[key[5:]] = request.form[key].strip()
    data['basic_info'] = basic_info

    # 创建产品记录
    ok, result = db.create_product(data)
    if not ok:
        return f"创建失败: {result}", 400

    # 处理图片上传
    asset_dir = get_product_asset_dir(data['product_id'])
    images = request.files.getlist('images')
    for i, img_file in enumerate(images):
        if img_file and img_file.filename and allowed_file(img_file.filename, config.ALLOWED_IMAGE_EXTENSIONS):
            fname = secure_filename(f"{uuid.uuid4().hex}_{img_file.filename}")
            filepath = os.path.join(asset_dir, 'images', fname)
            img_file.save(filepath)
            # 缩略图
            thumb_name = f"thumb_{fname}"
            make_thumbnail(filepath, os.path.join(asset_dir, 'images', thumb_name))
            # 更新图片记录
            conn = db.get_db()
            row = conn.execute('SELECT id FROM products WHERE product_id=?', (data['product_id'],)).fetchone()
            if row:
                img_type = 'main' if i == 0 else 'detail'
                conn.execute(
                    'INSERT INTO product_images (product_id, filename, type, sort_order) VALUES (?,?,?,?)',
                    (row['id'], fname, img_type, i)
                )
            conn.commit()
            conn.close()

    return redirect(url_for('products_page'))


@app.route('/products/<product_id>')
def product_detail(product_id):
    product = db.get_product_by_product_id(product_id)
    if not product:
        return '产品不存在', 404
    return render_template('product_detail.html', product=product)


@app.route('/products/<product_id>/edit', methods=['GET', 'POST'])
def product_edit(product_id):
    if request.method == 'GET':
        product = db.get_product_by_product_id(product_id)
        if not product:
            return '产品不存在', 404
        categories = db.get_category_tree()
        brands = db.get_all_brands()
        return render_template('product_form.html',
                               product=product,
                               categories=categories,
                               brands=brands)

    # POST: 更新产品
    data = {
        'product_name': request.form.get('product_name', '').strip(),
        'brand_id': request.form.get('brand_id', type=int),
        'category_id': request.form.get('category_id', type=int),
        'variant_of': request.form.get('variant_of', '').strip(),
        'detail_intro': request.form.get('detail_intro', '').strip(),
        'status': request.form.get('status', 'published'),
        'variants': [v.strip() for v in request.form.get('variants', '').split('\n') if v.strip()],
        'tags': [t.strip() for t in request.form.get('tags', '').split(',') if t.strip()],
        'index_keywords': [k.strip() for k in request.form.get('index_keywords', '').split(',') if k.strip()],
    }

    basic_info = {}
    for key in request.form:
        if key.startswith('info_'):
            basic_info[key[5:]] = request.form[key].strip()
    data['basic_info'] = basic_info

    ok, err = db.update_product(product_id, data)
    if not ok:
        return f"更新失败: {err}", 400

    # 处理新上传图片
    asset_dir = get_product_asset_dir(product_id)
    images = request.files.getlist('images')
    if images and any(img.filename for img in images):
        conn = db.get_db()
        row = conn.execute('SELECT id FROM products WHERE product_id=?', (product_id,)).fetchone()
        if row:
            # 获取现有图片最大 sort_order
            existing = conn.execute(
                'SELECT MAX(sort_order) as mx FROM product_images WHERE product_id=?',
                (row['id'],)
            ).fetchone()
            start_idx = (existing['mx'] or -1) + 1
            for i, img_file in enumerate(images):
                if img_file and img_file.filename and allowed_file(img_file.filename, config.ALLOWED_IMAGE_EXTENSIONS):
                    fname = secure_filename(f"{uuid.uuid4().hex}_{img_file.filename}")
                    filepath = os.path.join(asset_dir, 'images', fname)
                    img_file.save(filepath)
                    thumb_name = f"thumb_{fname}"
                    make_thumbnail(filepath, os.path.join(asset_dir, 'images', thumb_name))
                    conn.execute(
                        'INSERT INTO product_images (product_id, filename, type, sort_order) VALUES (?,?,?,?)',
                        (row['id'], fname, 'detail', start_idx + i)
                    )
        conn.commit()
        conn.close()

    return redirect(url_for('product_detail', product_id=product_id))


@app.route('/products/<product_id>/delete', methods=['POST'])
def product_delete(product_id):
    db.delete_product(product_id)
    return jsonify({'ok': True})


# --- 素材文件访问 ---

@app.route('/uploads/products/<product_id>/<sub>/<filename>')
def serve_asset(product_id, sub, filename):
    d = os.path.join(config.UPLOAD_FOLDER, product_id, sub)
    return send_from_directory(d, filename)


# --- 搜索页面 ---

@app.route('/search')
def search_page():
    q = request.args.get('q', '').strip()
    cat_id = request.args.get('category_id', type=int)
    brand_id = request.args.get('brand_id', type=int)

    results = []
    if q:
        results = db.search_products(q, category_id=cat_id, brand_id=brand_id)

    categories = db.get_all_categories()
    brands = db.get_all_brands()
    return render_template('search.html',
                           query=q,
                           results=results,
                           categories=categories,
                           brands=brands,
                           filter_cat=cat_id,
                           filter_brand=brand_id)


# ============================================================
#  API 路由（供 AIGC 系统调用）
# ============================================================

@app.route('/api/v1/search')
def api_search():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify({'code': 400, 'error': '缺少搜索关键词 q'})

    cat_id = request.args.get('category', type=int)
    brand_id = request.args.get('brand', type=int)
    limit = request.args.get('limit', 5, type=int)
    include_variants = request.args.get('include_variants', 'true') == 'true'

    results = db.search_products(q, category_id=cat_id, brand_id=brand_id, limit=limit)

    items = []
    for p in results:
        item = {
            'product_id': p['product_id'],
            'product_name': p['product_name'],
            'brand': p.get('brand_name', ''),
            'category_path': p.get('category_path', ''),
            'thumbnail': '',
            'match_score': 1.0,
        }
        if p.get('images'):
            img = p['images'][0]
            item['thumbnail'] = url_for('serve_asset',
                                        product_id=p['product_id'],
                                        sub='images',
                                        filename=f"thumb_{img['filename']}",
                                        _external=True)
        if include_variants and p.get('variants'):
            item['variants'] = p['variants']
        items.append(item)

    return jsonify({
        'code': 200,
        'query': q,
        'total': len(items),
        'results': items,
    })


@app.route('/api/v1/product/<product_id>/assets')
def api_product_assets(product_id):
    p = db.get_product_by_product_id(product_id)
    if not p:
        return jsonify({'code': 404, 'error': '产品不存在'})

    images = []
    for img in p.get('images', []):
        images.append({
            'url': url_for('serve_asset', product_id=product_id, sub='images',
                           filename=img['filename'], _external=True),
            'thumb_url': url_for('serve_asset', product_id=product_id, sub='images',
                                 filename=f"thumb_{img['filename']}", _external=True),
            'type': img.get('type', ''),
        })

    videos = []
    for vid in p.get('videos', []):
        videos.append({
            'url': url_for('serve_asset', product_id=product_id, sub='videos',
                           filename=vid['filename'], _external=True),
            'type': vid.get('type', ''),
            'duration': vid.get('duration', ''),
        })

    return jsonify({
        'code': 200,
        'data': {
            'product_id': p['product_id'],
            'product_name': p['product_name'],
            'brand': p.get('brand_name', ''),
            'category_path': p.get('category_path', ''),
            'detail_intro': p.get('detail_intro', ''),
            'basic_info': json.loads(p.get('basic_info', '{}')) if isinstance(p.get('basic_info'), str) else p.get('basic_info', {}),
            'images': images,
            'videos': videos,
        }
    })


@app.route('/api/v1/categories/tree')
def api_categories_tree():
    return jsonify(db.get_category_tree())


# ============================================================
#  审核回调
# ============================================================

review_log = []


@app.route('/api/v1/review/callback', methods=['POST'])
def api_review_callback():
    data = request.get_json(force=True)
    review_log.append({
        'search_id': data.get('search_id', ''),
        'product_id': data.get('product_id', ''),
        'reviewer': data.get('reviewer', ''),
        'decision': data.get('decision', ''),
        'comment': data.get('comment', ''),
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
    })
    return jsonify({'code': 200, 'message': '审核结果已记录'})


@app.route('/api/v1/review/log')
def api_review_log():
    return jsonify({'code': 200, 'data': review_log})


# ============================================================
#  API 测试页面
# ============================================================

@app.route('/api-demo')
def api_demo_page():
    return render_template('api_demo.html')


# ============================================================
#  启动
# ============================================================

if __name__ == '__main__':
    db.init_db()
    print("=" * 50)
    print("  产品资产库 Demo 已启动")
    print("  访问 http://localhost:8080")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=8080)
