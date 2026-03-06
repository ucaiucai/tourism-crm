# Tourism CRM

旅游服务公司游客管理平台代码骨架，包含：

- `backend`：`FastAPI + SQLAlchemy + MySQL + JWT`
- `frontend/admin-web`：后台管理端
- `frontend/mobile-h5`：移动录入端
- `infra`：Docker Compose、Nginx、容器构建文件

## 快速启动

### 1. 后端

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

数据库首次启动时会自动建表并注入演示数据，默认演示账号：

- `admin / 123456`
- `sales_li / 123456`
- `operator_wang / 123456`

### 2. 管理端

```bash
cd frontend/admin-web
npm install
npm run dev
```

### 3. 移动端

```bash
cd frontend/mobile-h5
npm install
npm run dev
```

### 4. 基础设施

```bash
cd infra
docker compose up -d --build
```

## Alembic 迁移

```bash
cd backend
alembic -c alembic.ini upgrade head
```

MySQL 容器初始化 SQL 位于 `infra/mysql/init/001_init_demo.sql`，便于容器首次启动时直接导入演示数据。
