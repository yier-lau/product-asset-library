"""
填充 Demo 数据：3 个一级分类、7 个二级分类、4 个品牌、15 个产品
"""
import os
import json
import database as db
from config import UPLOAD_FOLDER

# ---------- 初始化 ----------
db.init_db()

# ---------- 一级分类 ----------
print("创建一级分类...")
cat_level1 = [
    ('C01', '喂养用品', None, '材质,容量,适用月龄'),
    ('C02', '纸尿裤', None, '尺码,片数,适用体重'),
    ('C03', '童装童鞋', None, '面料,尺码,适用季节'),
]
for code, name, parent, fields in cat_level1:
    ok, err = db.add_category(code, name, parent, fields)
    print(f"  {name}: {'✓' if ok else '✗ '+str(err)}")

# ---------- 二级分类 ----------
print("创建二级分类...")

# 获取一级分类 ID
all_cats = db.get_all_categories()
cat_map = {c['name']: c['id'] for c in all_cats}

cat_level2 = [
    ('C01-01', '奶瓶', cat_map['喂养用品'], '材质,容量,奶嘴流速,适用月龄'),
    ('C01-02', '吸奶器', cat_map['喂养用品'], '类型,档位,供电方式'),
    ('C01-03', '水杯学饮杯', cat_map['喂养用品'], '材质,容量,适用月龄'),
    ('C02-01', '纸尿裤', cat_map['纸尿裤'], '尺码,片数,适用体重'),
    ('C02-02', '拉拉裤', cat_map['纸尿裤'], '尺码,片数,适用体重'),
    ('C03-01', '连体衣', cat_map['童装童鞋'], '面料,尺码,适用季节,适用性别'),
    ('C03-02', '婴儿鞋袜', cat_map['童装童鞋'], '面料,尺码,适用季节'),
]
for code, name, parent, fields in cat_level2:
    ok, err = db.add_category(code, name, parent, fields)
    print(f"  {name}: {'✓' if ok else '✗ '+str(err)}")

# 刷新分类 ID
all_cats = db.get_all_categories()
cat_map = {c['code']: c['id'] for c in all_cats}

# ---------- 品牌 ----------
print("创建品牌...")
brands = ['贝亲', '新安怡', '花王', '帮宝适', '英氏', '巴拉巴拉']
for b in brands:
    ok, err = db.add_brand(b)
    print(f"  {b}: {'✓' if ok else '✗ '+str(err)}")

# 刷新品牌 ID
all_brands = db.get_all_brands()
brand_map = {b['name']: b['id'] for b in all_brands}

# ---------- 产品 ----------
print("创建产品...")

products = [
    # ---- 喂养用品 > 奶瓶 ----
    {
        'product_id': 'P001',
        'product_name': '宽口径玻璃奶瓶 240ml',
        'brand_id': brand_map['贝亲'],
        'category_id': cat_map['C01-01'],
        'variant_of': '宽口径玻璃奶瓶系列',
        'variants': ['120ml 款', '160ml 款', '240ml 款'],
        'basic_info': {'材质': '硼硅玻璃', '容量': '240ml', '奶嘴流速': 'M号（3-6个月）', '适用月龄': '3-6个月'},
        'detail_intro': '贝亲宽口径玻璃奶瓶采用食品级硼硅玻璃材质，耐高温可达120℃，安全无毒。宽口径设计便于清洗和冲泡奶粉，搭配仿母乳实感奶嘴，帮助宝宝自然过渡。',
        'tags': ['新生儿', '防胀气', '宽口径', '易清洗', '玻璃材质'],
        'index_keywords': ['贝亲奶瓶', '宽口径奶瓶', '玻璃奶瓶', '新生儿奶瓶', '240ml奶瓶', '防胀气奶瓶'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P002',
        'product_name': 'PPSU宽口径奶瓶 330ml',
        'product_id_code': 'P002',
        'product_name_display': 'PPSU宽口径奶瓶 330ml',
        'brand_id': brand_map['贝亲'],
        'category_id': cat_map['C01-01'],
        'variant_of': 'PPSU奶瓶系列',
        'variants': ['160ml 款', '240ml 款', '330ml 款'],
        'basic_info': {'材质': 'PPSU', '容量': '330ml', '奶嘴流速': 'L号（6个月+）', '适用月龄': '6个月以上'},
        'detail_intro': '贝亲PPSU奶瓶采用德国巴斯夫PPSU原料，轻便耐摔，适合宝宝自主握持。琥珀色瓶身可直观看到刻度，耐高温180℃。',
        'tags': ['PPSU', '耐摔', '大容量', '自主喝奶'],
        'index_keywords': ['贝亲PPSU奶瓶', 'PPSU奶瓶', '大容量奶瓶', '330ml奶瓶', '耐摔奶瓶'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P003',
        'product_name': '自然原生宽口径奶瓶 260ml',
        'brand_id': brand_map['新安怡'],
        'category_id': cat_map['C01-01'],
        'variant_of': '自然原生系列',
        'variants': ['125ml 款', '260ml 款', '330ml 款'],
        'basic_info': {'材质': '聚丙烯(PP)', '容量': '260ml', '奶嘴流速': '2号（1个月+）', '适用月龄': '1个月以上'},
        'detail_intro': '飞利浦新安怡自然原生奶瓶采用花瓣纹奶嘴设计，模拟母乳形态，让宝宝自然含接。AirFlex排气系统有效减少胀气。',
        'tags': ['仿母乳', '防胀气', 'AirFlex', '聚丙烯'],
        'index_keywords': ['新安怡奶瓶', '自然原生奶瓶', '仿母乳奶瓶', '260ml奶瓶', '飞利浦奶瓶'],
        'images': [],
        'videos': [],
    },
    # ---- 喂养用品 > 吸奶器 ----
    {
        'product_id': 'P004',
        'product_name': '睿享智能电动吸奶器 S1',
        'brand_id': brand_map['贝亲'],
        'category_id': cat_map['C01-02'],
        'variant_of': '睿享系列',
        'variants': ['S1基础版', 'S2舒适版', 'S3旗舰版'],
        'basic_info': {'类型': '双侧电动', '档位': '9档', '供电方式': '充电/插电双模'},
        'detail_intro': '贝亲睿享智能吸奶器S1采用无痛泌乳技术，模拟宝宝吸吮节奏，9档力度可调。静音设计，夜间使用不打扰。',
        'tags': ['电动吸奶器', '双侧', '静音', '无痛', '便携'],
        'index_keywords': ['贝亲吸奶器', '电动吸奶器', '双侧吸奶器', '静音吸奶器', '无痛吸奶器'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P005',
        'product_name': '自然韵律双边电动吸奶器',
        'brand_id': brand_map['新安怡'],
        'category_id': cat_map['C01-02'],
        'variant_of': '自然韵律系列',
        'variants': ['单边版', '双边版'],
        'basic_info': {'类型': '双侧电动', '档位': '8档', '供电方式': '充电式'},
        'detail_intro': '飞利浦新安怡自然韵律吸奶器模拟宝宝吸吮-吞咽-呼吸的自然节奏，先刺激泌乳再转换吸乳模式。',
        'tags': ['电动吸奶器', '双侧', '自然韵律', '充电便携'],
        'index_keywords': ['新安怡吸奶器', '双边吸奶器', '自然韵律', '飞利浦吸奶器'],
        'images': [],
        'videos': [],
    },
    # ---- 喂养用品 > 水杯学饮杯 ----
    {
        'product_id': 'P006',
        'product_name': '鸭嘴学饮杯 200ml',
        'brand_id': brand_map['贝亲'],
        'category_id': cat_map['C01-03'],
        'variant_of': '学饮杯系列',
        'variants': ['鸭嘴杯200ml', '吸管杯240ml', '敞口杯180ml'],
        'basic_info': {'材质': 'Tritan', '容量': '200ml', '适用月龄': '6个月以上'},
        'detail_intro': '贝亲学饮杯采用Tritan材质，不含BPA。鸭嘴设计帮助宝宝从奶瓶过渡到水杯，防漏设计外出无忧。',
        'tags': ['学饮杯', '鸭嘴杯', '防漏', 'Tritan'],
        'index_keywords': ['贝亲学饮杯', '鸭嘴杯', '学饮杯', '宝宝水杯', '防漏水杯'],
        'images': [],
        'videos': [],
    },
    # ---- 纸尿裤 > 纸尿裤 ----
    {
        'product_id': 'P007',
        'product_name': '妙而舒纸尿裤 M码',
        'brand_id': brand_map['花王'],
        'category_id': cat_map['C02-01'],
        'variant_of': '妙而舒系列',
        'variants': ['NB码', 'S码', 'M码', 'L码', 'XL码'],
        'basic_info': {'尺码': 'M', '片数': '64片/包', '适用体重': '6-11kg'},
        'detail_intro': '花王妙而舒纸尿裤采用超强吸收芯体，12小时干爽。3D立体护围设计，贴合宝宝大腿曲线，有效防侧漏。',
        'tags': ['纸尿裤', '干爽', '防侧漏', '透气', '3D护围'],
        'index_keywords': ['花王纸尿裤', '妙而舒', 'M码纸尿裤', '干爽纸尿裤', '防漏纸尿裤', '花王妙而舒'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P008',
        'product_name': '妙而舒纸尿裤 L码',
        'brand_id': brand_map['花王'],
        'category_id': cat_map['C02-01'],
        'variant_of': '妙而舒系列',
        'variants': ['NB码', 'S码', 'M码', 'L码', 'XL码'],
        'basic_info': {'尺码': 'L', '片数': '54片/包', '适用体重': '9-14kg'},
        'detail_intro': '花王妙而舒L码纸尿裤，专为好动期宝宝设计。超强吸收芯体，12小时干爽。3D立体护围设计，贴合宝宝大腿曲线。',
        'tags': ['纸尿裤', '干爽', '防侧漏', '透气'],
        'index_keywords': ['花王纸尿裤', '妙而舒', 'L码纸尿裤', '大码纸尿裤', '花王妙而舒L'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P009',
        'product_name': '一级帮宝适纸尿裤 M码',
        'brand_id': brand_map['帮宝适'],
        'category_id': cat_map['C02-01'],
        'variant_of': '一级帮系列',
        'variants': ['S码', 'M码', 'L码', 'XL码'],
        'basic_info': {'尺码': 'M', '片数': '68片/包', '适用体重': '6-11kg'},
        'detail_intro': '帮宝适一级帮纸尿裤采用日本进口SAP高分子吸收材料，轻薄透气。蜂窝柔点表层减少皮肤接触面积，保护宝宝娇嫩肌肤。',
        'tags': ['纸尿裤', '轻薄', '透气', '柔点表层', '进口'],
        'index_keywords': ['帮宝适纸尿裤', '一级帮', 'M码纸尿裤', '薄纸尿裤', '帮宝适一级帮'],
        'images': [],
        'videos': [],
    },
    # ---- 纸尿裤 > 拉拉裤 ----
    {
        'product_id': 'P010',
        'product_name': '妙而舒拉拉裤 XL码',
        'brand_id': brand_map['花王'],
        'category_id': cat_map['C02-02'],
        'variant_of': '妙而舒拉拉裤系列',
        'variants': ['L码', 'XL码', 'XXL码'],
        'basic_info': {'尺码': 'XL', '片数': '38片/包', '适用体重': '12-17kg'},
        'detail_intro': '花王妙而舒拉拉裤XL码，弹力腰围360°贴合，穿脱如小内裤般方便。学步期宝宝穿着不勒肚子。',
        'tags': ['拉拉裤', '弹力腰围', '学步期', '穿脱方便'],
        'index_keywords': ['花王拉拉裤', '妙而舒拉拉裤', 'XL拉拉裤', '学步裤', '花王学步裤'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P011',
        'product_name': '一级帮宝适拉拉裤 L码',
        'brand_id': brand_map['帮宝适'],
        'category_id': cat_map['C02-02'],
        'variant_of': '一级帮拉拉裤系列',
        'variants': ['M码', 'L码', 'XL码'],
        'basic_info': {'尺码': 'L', '片数': '42片/包', '适用体重': '9-14kg'},
        'detail_intro': '帮宝适一级帮拉拉裤L码，S形曲线剪裁贴合宝宝体型。360°弹力腰围配合超薄吸收芯，活动自如不闷热。',
        'tags': ['拉拉裤', '弹力腰围', '超薄', 'S曲线'],
        'index_keywords': ['帮宝适拉拉裤', '一级帮拉拉裤', 'L码拉拉裤', '帮宝适学步裤'],
        'images': [],
        'videos': [],
    },
    # ---- 童装童鞋 > 连体衣 ----
    {
        'product_id': 'P012',
        'product_name': '有机棉婴儿连体衣 66码',
        'brand_id': brand_map['英氏'],
        'category_id': cat_map['C03-01'],
        'variant_of': '有机棉系列',
        'variants': ['52码', '59码', '66码', '73码'],
        'basic_info': {'面料': '100%有机棉', '尺码': '66', '适用季节': '四季通用', '适用性别': '男女通用'},
        'detail_intro': '英氏有机棉连体衣采用GOTS认证有机棉，零甲醛零荧光剂。按扣设计从领口到裆部全开，方便穿脱换尿布。',
        'tags': ['有机棉', '连体衣', '婴幼儿', '按扣', 'GOTS认证'],
        'index_keywords': ['英氏连体衣', '有机棉连体衣', '婴儿连体衣', '66码连体衣', '新生儿衣服'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P013',
        'product_name': '纯棉纱布连体衣 73码',
        'brand_id': brand_map['巴拉巴拉'],
        'category_id': cat_map['C03-01'],
        'variant_of': '纱布系列',
        'variants': ['59码', '66码', '73码', '80码'],
        'basic_info': {'面料': '纯棉纱布', '尺码': '73', '适用季节': '夏季', '适用性别': '男女通用'},
        'detail_intro': '巴拉巴拉纯棉纱布连体衣采用双层棉纱面料，透气吸汗，适合夏季穿着。弹力领口设计方便套头穿脱。',
        'tags': ['纯棉', '纱布', '连体衣', '夏季', '透气'],
        'index_keywords': ['巴拉巴拉连体衣', '纱布连体衣', '婴儿连体衣', '73码连体衣', '夏季婴儿服'],
        'images': [],
        'videos': [],
    },
    # ---- 童装童鞋 > 婴儿鞋袜 ----
    {
        'product_id': 'P014',
        'product_name': '婴儿学步鞋 12cm',
        'brand_id': brand_map['英氏'],
        'category_id': cat_map['C03-02'],
        'variant_of': '学步鞋系列',
        'variants': ['11cm', '12cm', '13cm'],
        'basic_info': {'面料': '超纤皮+网面', '尺码': '12cm/内长', '适用季节': '春夏'},
        'detail_intro': '英氏学步鞋采用1/3处科学弯曲设计，鞋底防滑纹理，鞋头加宽防踢。魔术贴设计方便穿脱。',
        'tags': ['学步鞋', '防滑', '加宽鞋头', '魔术贴'],
        'index_keywords': ['英氏学步鞋', '婴儿学步鞋', '12cm学步鞋', '宝宝鞋', '防滑学步鞋'],
        'images': [],
        'videos': [],
    },
    {
        'product_id': 'P015',
        'product_name': '婴儿软底防滑袜 3双装',
        'brand_id': brand_map['巴拉巴拉'],
        'category_id': cat_map['C03-02'],
        'variant_of': '',
        'variants': ['S码', 'M码', 'L码'],
        'basic_info': {'面料': '精梳棉+氨纶', '尺码': 'M（6-12个月）', '适用季节': '四季通用'},
        'detail_intro': '巴拉巴拉婴儿防滑袜采用精梳棉材质，袜底硅胶防滑颗粒。无骨缝制工艺，不硌宝宝脚趾。',
        'tags': ['防滑袜', '软底', '精梳棉', '无骨缝制'],
        'index_keywords': ['巴拉巴拉防滑袜', '婴儿袜子', '防滑袜', '软底袜', '宝宝防滑袜'],
        'images': [],
        'videos': [],
    },
]

for p in products:
    ok, result = db.create_product(p)
    print(f"  {p['product_name']}: {'✓' if ok else '✗ '+str(result)}")

# ---------- 为每个产品生成占位图 ----------
print("\n生成占位图...")
from PIL import Image, ImageDraw, ImageFont

PLACEHOLDER_COLORS = [
    '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4',
    '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F',
    '#BB8FCE', '#85C1E9', '#F8C471', '#82E0AA',
    '#F1948A', '#85929E', '#AED6F1',
]

for i, p in enumerate(products):
    pid = p['product_id']
    asset_dir = os.path.join(UPLOAD_FOLDER, pid, 'images')
    os.makedirs(asset_dir, exist_ok=True)

    # 生成一张占位主图
    color = PLACEHOLDER_COLORS[i % len(PLACEHOLDER_COLORS)]
    img = Image.new('RGB', (800, 800), color)
    draw = ImageDraw.Draw(img)

    # 居中文字
    text = p['product_name']
    try:
        font = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc', 32)
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((800 - tw) / 2, (800 - th) / 2 - 30), text, fill='white', font=font)

    # 品牌名
    brand_name = [b for b in brands if p['brand_id'] == brand_map.get(b)]
    brand_text = brand_name[0] if brand_name else ''
    if brand_text:
        try:
            font_sm = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc', 22)
        except Exception:
            font_sm = ImageFont.load_default()
        bbox2 = draw.textbbox((0, 0), brand_text, font=font_sm)
        bw, bh = bbox2[2] - bbox2[0], bbox2[3] - bbox2[1]
        draw.text(((800 - bw) / 2, (800 + th) / 2 + 20), brand_text, fill='rgba(255,255,255,180)', font=font_sm)

    main_path = os.path.join(asset_dir, 'main.jpg')
    img.save(main_path, quality=85)

    # 缩略图
    thumb = img.copy()
    thumb.thumbnail((300, 300))
    thumb_path = os.path.join(asset_dir, 'thumb_main.jpg')
    thumb.save(thumb_path, quality=80)

    # 更新数据库图片记录
    conn = db.get_db()
    row = conn.execute('SELECT id FROM products WHERE product_id=?', (pid,)).fetchone()
    if row:
        conn.execute(
            'INSERT INTO product_images (product_id, filename, type, sort_order) VALUES (?,?,?,?)',
            (row['id'], 'main.jpg', 'main', 0)
        )
    conn.commit()
    conn.close()

    print(f"  {pid} 占位图已生成")

print("\n" + "=" * 50)
print("  Demo 数据填充完成！")
print(f"  产品数: {len(products)}")
print(f"  分类数: {len(db.get_all_categories())}")
print(f"  品牌数: {len(db.get_all_brands())}")
print("=" * 50)
