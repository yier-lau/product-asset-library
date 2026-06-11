# 📦 产品资产库

面向 AIGC 内容生产的产品资产库。三级分类 → 型号级索引 → 全文检索 → API 调用，本地优先部署，保留审核节点。

---

## 这是什么

一个专为 AIGC 内容生产系统设计的素材管理工具。把产品按「**一级分类 → 二级分类 → 产品型号**」三级组织，每个型号独立可索引。AIGC 系统通过 REST API 检索素材，中间经人工审核节点确认后引用。本版本为 **Demo**，以母婴品类为样例数据。

## 为什么做

直接用文件夹 + 关键词命名的方式管理产品素材有三个问题：

1. **搜不准** — 搜一个关键词蹦出一堆不相关的产品，跨品牌、跨品类混杂
2. **引不牢** — AIGC 系统拿素材靠人工复制粘贴，没有标准化接口
3. **管不了** — 没有分类结构、没有索引关键词、没有审核节点，素材多了就失控

这个项目用**数据库 + 全文检索 + API**的方式解决这三个问题。

## 核心规则

| # | 规则 | 说明 |
|---|---|---|
| 1 | 一个型号一个坑 | 每个产品型号拥有独立索引单元，不串门 |
| 2 | 搜啥出啥 | 搜索已有产品关键词 → 100% 命中 |
| 3 | 不跨品牌混杂 | 搜「奶瓶」不能同时返回贝亲和新安怡混在一起 |
| 4 | 同款可选 | 如果命中同一产品的多个规格变体，作为可选项展示 |

## 技术栈

| 层 | 技术 | 说明 |
|---|---|---|
| 后端 | Python Flask | 轻量 Web 框架 |
| 数据库 | SQLite + FTS5 | 全文检索，零配置 |
| 前端 | Jinja2 + Vanilla JS | 无构建步骤 |
| 图片 | Pillow | 自动生成缩略图 |
| 文件存储 | 本地磁盘 | 按 `{product_id}/images/` 组织 |

## Demo 数据

| 维度 | 内容 |
|---|---|
| 一级分类 | 喂养用品、纸尿裤、童装童鞋 |
| 二级分类 | 奶瓶 / 吸奶器 / 学饮杯 / 纸尿裤 / 拉拉裤 / 连体衣 / 婴儿鞋袜 |
| 品牌 | 贝亲、新安怡、花王、帮宝适、英氏、巴拉巴拉 |
| 产品 | 15 个型号（含变体、标签、索引关键词、占位图） |

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 初始化数据库并填充 Demo 数据
python seed_data.py

# 3. 启动服务
python app.py

# 4. 打开浏览器
open http://localhost:8080
```

## 项目结构

```
product-asset-library/
├── app.py                # Flask 主应用
├── database.py           # 数据库层（SQLite + FTS5）
├── config.py             # 配置
├── requirements.txt      # 依赖
├── seed_data.py          # Demo 数据填充
├── static/
│   ├── css/style.css
│   └── js/app.js
├── templates/
│   ├── base.html         # 页面骨架
│   ├── index.html        # 首页仪表盘
│   ├── categories.html   # 分类 + 品牌管理
│   ├── products.html     # 产品网格
│   ├── product_form.html # 产品新增/编辑
│   ├── product_detail.html # 产品详情
│   ├── search.html       # 检索中心 + 审核模拟
│   └── api_demo.html     # API 测试页
└── uploads/products/     # 本地素材存储
```

## API 接口

### 检索

```bash
GET /api/v1/search?q={关键词}&limit=5&category={分类ID}&brand={品牌ID}
```

### 获取产品素材

```bash
GET /api/v1/product/{product_id}/assets
```

### 分类树

```bash
GET /api/v1/categories/tree
```

### 审核回调

```bash
POST /api/v1/review/callback
```

详见 `http://localhost:8080/api-demo` 页面。

## 页面预览

| 页面 | URL |
|---|---|
| 首页仪表盘 | `/` |
| 分类管理 | `/categories` |
| 产品列表 | `/products` |
| 新增产品 | `/products/new` |
| 检索中心 | `/search` |
| API 测试 | `/api-demo` |

## 部署方案

- **Demo 阶段**：本地单机 Flask + SQLite，手动管理
- **生产阶段**：PostgreSQL / MySQL + Elasticsearch + 前端 SPA，索引增量同步至服务器

详见项目 `PRD.md` 文档。

## 相关文档

- [产品资产库 PRD (完整)](../产品资产库_PRD.md)
- [需求补充问卷](../产品资产库_需求补充问卷.md)

## License

MIT
