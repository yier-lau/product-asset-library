import sqlite3
import os
from config import DATABASE


def get_db():
    conn = sqlite3.connect(DATABASE, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # 分类表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            parent_id INTEGER DEFAULT NULL,
            sort_order INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            info_fields TEXT DEFAULT '',
            FOREIGN KEY (parent_id) REFERENCES categories(id)
        )
    ''')

    # 品牌表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS brands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            is_active INTEGER DEFAULT 1
        )
    ''')

    # 产品表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT UNIQUE NOT NULL,
            product_name TEXT NOT NULL,
            brand_id INTEGER,
            category_id INTEGER NOT NULL,
            variant_of TEXT DEFAULT '',
            basic_info TEXT DEFAULT '{}',
            detail_intro TEXT DEFAULT '',
            status TEXT DEFAULT 'published',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (brand_id) REFERENCES brands(id),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    ''')

    # 产品变体
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_variants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            variant_name TEXT NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    ''')

    # 产品图片
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            type TEXT DEFAULT 'main',
            sort_order INTEGER DEFAULT 0,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    ''')

    # 产品视频
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            type TEXT DEFAULT '',
            duration TEXT DEFAULT '',
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    ''')

    # 产品标签
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    ''')

    # 索引关键词
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_keywords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            keyword TEXT NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    ''')

    # FTS5 全文搜索虚拟表
    cursor.execute('''
        CREATE VIRTUAL TABLE IF NOT EXISTS product_fts USING fts5(
            product_name,
            brand_name,
            category_path,
            detail_intro,
            tags,
            keywords
        )
    ''')

    conn.commit()
    conn.close()


# ============================================================
#  分类查询
# ============================================================

def get_all_categories():
    conn = get_db()
    rows = conn.execute(
        'SELECT * FROM categories WHERE is_active=1 ORDER BY sort_order'
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_category_tree():
    """返回分类树 [{...}, children: [...]]"""
    all_cats = get_all_categories()
    roots = [c for c in all_cats if c['parent_id'] is None]
    for root in roots:
        root['children'] = [c for c in all_cats if c['parent_id'] == root['id']]
        for child in root['children']:
            child['children'] = [c for c in all_cats if c['parent_id'] == child['id']]
    return roots


def get_category_by_id(cat_id):
    conn = get_db()
    row = conn.execute('SELECT * FROM categories WHERE id=?', (cat_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_category_path(cat_id):
    """返回 "一级分类 > 二级分类" 路径字符串"""
    cat = get_category_by_id(cat_id)
    if not cat:
        return ''
    if cat['parent_id'] is None:
        return cat['name']
    parent = get_category_by_id(cat['parent_id'])
    return f"{parent['name']} > {cat['name']}" if parent else cat['name']


def add_category(code, name, parent_id=None, info_fields=''):
    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO categories (code, name, parent_id, info_fields) VALUES (?,?,?,?)',
            (code, name, parent_id, info_fields)
        )
        conn.commit()
        return True, None
    except sqlite3.IntegrityError as e:
        return False, str(e)
    finally:
        conn.close()


def update_category(cat_id, name=None, info_fields=None):
    conn = get_db()
    fields = {}
    if name is not None:
        fields['name'] = name
    if info_fields is not None:
        fields['info_fields'] = info_fields
    if fields:
        sets = ', '.join(f'{k}=?' for k in fields)
        vals = list(fields.values()) + [cat_id]
        conn.execute(f'UPDATE categories SET {sets} WHERE id=?', vals)
    conn.commit()
    conn.close()


def delete_category(cat_id):
    conn = get_db()
    conn.execute('UPDATE categories SET is_active=0 WHERE id=?', (cat_id,))
    conn.commit()
    conn.close()


# ============================================================
#  品牌查询
# ============================================================

def get_all_brands():
    conn = get_db()
    rows = conn.execute(
        'SELECT * FROM brands WHERE is_active=1 ORDER BY name'
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_brand_by_id(brand_id):
    conn = get_db()
    row = conn.execute('SELECT * FROM brands WHERE id=?', (brand_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def add_brand(name):
    conn = get_db()
    try:
        conn.execute('INSERT INTO brands (name) VALUES (?)', (name,))
        conn.commit()
        return True, None
    except sqlite3.IntegrityError as e:
        return False, str(e)
    finally:
        conn.close()


# ============================================================
#  产品查询
# ============================================================

def format_product(row):
    """把数据库行格式化为完整产品 dict"""
    if not row:
        return None
    p = dict(row)
    conn = get_db()

    # 品牌
    if p.get('brand_id'):
        brand = conn.execute('SELECT name FROM brands WHERE id=?', (p['brand_id'],)).fetchone()
        p['brand_name'] = brand['name'] if brand else ''

    # 分类路径
    p['category_path'] = get_category_path(p['category_id'])

    # 变体
    variants = conn.execute(
        'SELECT variant_name FROM product_variants WHERE product_id=?', (p['id'],)
    ).fetchall()
    p['variants'] = [v['variant_name'] for v in variants]

    # 图片
    images = conn.execute(
        'SELECT * FROM product_images WHERE product_id=? ORDER BY sort_order', (p['id'],)
    ).fetchall()
    p['images'] = [dict(img) for img in images]

    # 视频
    videos = conn.execute(
        'SELECT * FROM product_videos WHERE product_id=?', (p['id'],)
    ).fetchall()
    p['videos'] = [dict(v) for v in videos]

    # 标签
    tags = conn.execute(
        'SELECT tag FROM product_tags WHERE product_id=?', (p['id'],)
    ).fetchall()
    p['tags'] = [t['tag'] for t in tags]

    # 索引关键词
    keywords = conn.execute(
        'SELECT keyword FROM product_keywords WHERE product_id=?', (p['id'],)
    ).fetchall()
    p['index_keywords'] = [k['keyword'] for k in keywords]

    conn.close()
    return p


def get_product_by_product_id(product_id):
    conn = get_db()
    row = conn.execute(
        'SELECT * FROM products WHERE product_id=?', (product_id,)
    ).fetchone()
    conn.close()
    return format_product(row)


def get_products(category_id=None, brand_id=None, status='published', limit=50, offset=0):
    conn = get_db()
    query = 'SELECT * FROM products WHERE 1=1'
    params = []
    if category_id:
        query += ' AND category_id=?'
        params.append(category_id)
    if brand_id:
        query += ' AND brand_id=?'
        params.append(brand_id)
    if status:
        query += ' AND status=?'
        params.append(status)
    query += ' ORDER BY updated_at DESC LIMIT ? OFFSET ?'
    params.extend([limit, offset])
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [format_product(r) for r in rows]


def search_products(keyword, category_id=None, brand_id=None, limit=10):
    """FTS5 全文搜索"""
    conn = get_db()

    # 重建 FTS 索引（简化方案：先清空再全量重建）
    conn.execute('DELETE FROM product_fts')
    products = conn.execute('''
        SELECT p.id, p.product_name, b.name as brand_name,
               p.detail_intro, p.category_id
        FROM products p
        LEFT JOIN brands b ON p.brand_id = b.id
        WHERE p.status='published'
    ''').fetchall()

    for prod in products:
        tags = conn.execute(
            'SELECT tag FROM product_tags WHERE product_id=?', (prod['id'],)
        ).fetchall()
        keywords = conn.execute(
            'SELECT keyword FROM product_keywords WHERE product_id=?', (prod['id'],)
        ).fetchall()
        cat_path = get_category_path(prod['category_id'])

        conn.execute(
            'INSERT INTO product_fts(rowid, product_name, brand_name, category_path, detail_intro, tags, keywords) '
            'VALUES (?,?,?,?,?,?,?)',
            (
                prod['id'],
                prod['product_name'],
                prod['brand_name'] or '',
                cat_path,
                prod['detail_intro'] or '',
                ' '.join(t['tag'] for t in tags),
                ' '.join(k['keyword'] for k in keywords),
            )
        )


    conn.commit()  # 提交 FTS 索引重建
    # 搜索
    query = 'SELECT rowid FROM product_fts WHERE product_fts MATCH ?'
    params = [keyword]

    if category_id:
        query += ' AND rowid IN (SELECT id FROM products WHERE category_id=?)'
        params.append(category_id)

    query += ' ORDER BY rank LIMIT ?'
    params.append(limit)

    try:
        rows = conn.execute(query, params).fetchall()
    except sqlite3.OperationalError:
        # FTS 语法错误时回退到 LIKE
        like_q = f'%{keyword}%'
        rows = conn.execute(
            '''SELECT id as rowid FROM products
               WHERE product_name LIKE ? AND status='published'
               ORDER BY updated_at DESC LIMIT ?''',
            (like_q, limit)
        ).fetchall()

    results = []
    for r in rows:
        prod = get_product_by_id_internal(conn, r['rowid'])
        if prod:
            if brand_id and prod.get('brand_id') != brand_id:
                continue
            results.append(prod)

    conn.close()
    return results


def get_product_by_id_internal(conn, product_id):
    """内部使用：传入已有连接"""
    row = conn.execute('SELECT * FROM products WHERE id=?', (product_id,)).fetchone()
    if not row:
        return None
    # 简化版格式化，不重新开连接
    p = dict(row)
    if p.get('brand_id'):
        brand = conn.execute('SELECT name FROM brands WHERE id=?', (p['brand_id'],)).fetchone()
        p['brand_name'] = brand['name'] if brand else ''
    p['category_path'] = get_category_path(p['category_id'])
    variants = conn.execute(
        'SELECT variant_name FROM product_variants WHERE product_id=?', (p['id'],)
    ).fetchall()
    p['variants'] = [v['variant_name'] for v in variants]
    images = conn.execute(
        'SELECT * FROM product_images WHERE product_id=? ORDER BY sort_order', (p['id'],)
    ).fetchall()
    p['images'] = [dict(img) for img in images]
    tags = conn.execute(
        'SELECT tag FROM product_tags WHERE product_id=?', (p['id'],)
    ).fetchall()
    p['tags'] = [t['tag'] for t in tags]
    keywords = conn.execute(
        'SELECT keyword FROM product_keywords WHERE product_id=?', (p['id'],)
    ).fetchall()
    p['index_keywords'] = [k['keyword'] for k in keywords]
    return p


def create_product(data):
    """创建产品，data 为 dict"""
    conn = get_db()
    import json
    try:
        cursor = conn.execute('''
            INSERT INTO products (product_id, product_name, brand_id, category_id,
                                  variant_of, basic_info, detail_intro, status)
            VALUES (?,?,?,?,?,?,?,?)
        ''', (
            data['product_id'],
            data['product_name'],
            data.get('brand_id'),
            data['category_id'],
            data.get('variant_of', ''),
            json.dumps(data.get('basic_info', {}), ensure_ascii=False),
            data.get('detail_intro', ''),
            data.get('status', 'published'),
        ))
        product_pk = cursor.lastrowid

        # 变体
        for v in data.get('variants', []):
            if v.strip():
                conn.execute(
                    'INSERT INTO product_variants (product_id, variant_name) VALUES (?,?)',
                    (product_pk, v.strip())
                )

        # 图片
        for i, img in enumerate(data.get('images', [])):
            conn.execute(
                'INSERT INTO product_images (product_id, filename, type, sort_order) VALUES (?,?,?,?)',
                (product_pk, img['filename'], img.get('type', 'main'), i)
            )

        # 视频
        for vid in data.get('videos', []):
            conn.execute(
                'INSERT INTO product_videos (product_id, filename, type, duration) VALUES (?,?,?,?)',
                (product_pk, vid['filename'], vid.get('type', ''), vid.get('duration', ''))
            )

        # 标签
        for tag in data.get('tags', []):
            if tag.strip():
                conn.execute(
                    'INSERT INTO product_tags (product_id, tag) VALUES (?,?)',
                    (product_pk, tag.strip())
                )

        # 索引关键词
        for kw in data.get('index_keywords', []):
            if kw.strip():
                conn.execute(
                    'INSERT INTO product_keywords (product_id, keyword) VALUES (?,?)',
                    (product_pk, kw.strip())
                )

        conn.commit()
        return True, data['product_id']
    except sqlite3.IntegrityError as e:
        return False, str(e)
    finally:
        conn.close()


def update_product(product_id, data):
    """更新产品"""
    conn = get_db()
    import json

    row = conn.execute('SELECT id FROM products WHERE product_id=?', (product_id,)).fetchone()
    if not row:
        conn.close()
        return False, '产品不存在'

    pk = row['id']

    conn.execute('''
        UPDATE products SET product_name=?, brand_id=?, category_id=?,
        variant_of=?, basic_info=?, detail_intro=?, status=?,
        updated_at=CURRENT_TIMESTAMP
        WHERE id=?
    ''', (
        data['product_name'],
        data.get('brand_id'),
        data['category_id'],
        data.get('variant_of', ''),
        json.dumps(data.get('basic_info', {}), ensure_ascii=False),
        data.get('detail_intro', ''),
        data.get('status', 'published'),
        pk,
    ))

    # 重建关联数据（先删后插）
    for table in ['product_variants', 'product_tags', 'product_keywords']:
        conn.execute(f'DELETE FROM {table} WHERE product_id=?', (pk,))

    for v in data.get('variants', []):
        if v.strip():
            conn.execute('INSERT INTO product_variants (product_id, variant_name) VALUES (?,?)', (pk, v.strip()))

    for tag in data.get('tags', []):
        if tag.strip():
            conn.execute('INSERT INTO product_tags (product_id, tag) VALUES (?,?)', (pk, tag.strip()))

    for kw in data.get('index_keywords', []):
        if kw.strip():
            conn.execute('INSERT INTO product_keywords (product_id, keyword) VALUES (?,?)', (pk, kw.strip()))

    conn.commit()
    conn.close()
    return True, None


def delete_product(product_id):
    conn = get_db()
    conn.execute("UPDATE products SET status='archived' WHERE product_id=?", (product_id,))
    conn.commit()
    conn.close()


def get_product_count():
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) as cnt FROM products WHERE status='published'").fetchone()
    conn.close()
    return row['cnt'] if row else 0


def get_product_count_by_category():
    conn = get_db()
    rows = conn.execute('''
        SELECT c.id, c.name, COUNT(p.id) as cnt
        FROM categories c
        LEFT JOIN products p ON p.category_id=c.id AND p.status='published'
        WHERE c.is_active=1
        GROUP BY c.id
        ORDER BY c.sort_order
    ''').fetchall()
    conn.close()
    return [dict(r) for r in rows]
