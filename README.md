# 缘来是你 - 智能相亲匹配平台（全栈版）

> 基于 FastAPI + 纯前端的全栈相亲匹配系统，支持管理员登记、智能匹配、一次性分享链接（防二次转发）。

---

## 📁 项目结构

```
blind-date-fullstack/
├── main.py              # FastAPI 后端主程序
├── requirements.txt     # Python 依赖
├── vercel.json          # Vercel 部署配置
├── render.yaml          # Render 部署配置
├── .env.example         # 环境变量示例
└── static/
    └── index.html       # 前端页面（自动由后端托管）
```

---

## 🚀 快速部署（推荐 Render）

Render 提供**免费的长期运行 Web 服务**，内存数据不会丢失（适合小规模的相亲活动）。

### 步骤 1：Fork/上传代码到 GitHub

1. 在 GitHub 创建新仓库，例如 `blind-date-match`
2. 将本项目所有文件上传到仓库根目录
3. 确保 `static/index.html` 也在仓库中

### 步骤 2：部署到 Render

1. 打开 [render.com](https://render.com)，用 GitHub 账号登录
2. 点击 **New +** → **Web Service**
3. 选择你的 `blind-date-match` 仓库
4. 配置如下：
   - **Name**: `blind-date-match`
   - **Runtime**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. 点击 **Advanced** 添加环境变量：
   - `ADMIN_PASSWORD` = 你想设置的管理员密码（如 `yourpassword123`）
   - `ADMIN_TOKEN` = 随机字符串（如 `sk-abc123xyz`）
6. 点击 **Create Web Service**

等待约 2 分钟部署完成，访问分配的域名即可使用！

---

## 🚀 部署到 Vercel

Vercel 是 Serverless 架构，**每次调用都是新实例**，内存数据会丢失。如需使用 Vercel，建议配合 **Upstash Redis** 或 **Supabase PostgreSQL** 做数据持久化。

### 步骤 1：准备代码

确保仓库中包含 `vercel.json`。

### 步骤 2：部署

1. 打开 [vercel.com](https://vercel.com)，导入 GitHub 仓库
2. 在 **Environment Variables** 中添加：
   - `ADMIN_PASSWORD`
   - `ADMIN_TOKEN`
3. 点击 **Deploy**

> ⚠️ **注意**：Vercel 免费版的 Serverless Function 有冷启动和内存不持久化的问题，建议仅用于演示，生产环境请使用 Render 或配合数据库。

---

## 🔧 环境变量说明

| 变量名 | 必填 | 说明 |
|--------|------|------|
| `ADMIN_PASSWORD` | ✅ | 管理员登录密码 |
| `ADMIN_TOKEN` | ✅ | 内部 API 调用令牌（随机字符串即可） |

---

## 📱 使用流程

### 管理员操作

1. 访问部署后的域名
2. 点击「管理员登录」，输入密码
3. 在「管理员后台」登记相亲人员信息
4. 点击「生成新链接」获得一次性分享链接
5. 将链接通过微信/短信发送给相亲对象

### 访客操作

1. 收到链接后点击打开（链接格式：`https://你的域名.com/?token=xxx`）
2. 输入手机号进行验证
3. 验证通过后可浏览所有相亲资料
4. **二次转发链接将自动失效**，保护隐私

---

## 🔒 安全说明

- 当前版本使用**内存存储**，数据在服务重启后会清空
- 如需持久化，建议接入 **PostgreSQL** 或 **MongoDB**
- 管理员密码和 Token 通过环境变量配置，不会暴露在代码中
- 分享链接为一次性使用，验证手机号后即刻失效

---

## 🛠️ 本地开发

```bash
# 1. 克隆仓库
git clone https://github.com/你的用户名/blind-date-match.git
cd blind-date-match

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 设置环境变量（Windows 用 set）
export ADMIN_PASSWORD=yourpassword
export ADMIN_TOKEN=yourtoken

# 5. 启动服务
uvicorn main:app --reload

# 6. 打开浏览器访问 http://localhost:8000
```

---

## 📄 API 文档

服务启动后访问 `/docs` 可查看自动生成的 Swagger API 文档。

主要接口：

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/admin/login` | 管理员登录 |
| GET | `/api/persons` | 获取人员列表 |
| POST | `/api/persons` | 添加人员（需管理员权限） |
| DELETE | `/api/persons/{id}` | 删除人员（需管理员权限） |
| POST | `/api/tokens` | 生成分享 Token（需管理员权限） |
| POST | `/api/verify` | 验证手机号和 Token |
| GET | `/api/tokens/{token}` | 查询 Token 状态 |

---

## 💡 后续优化建议

1. **数据库持久化**：接入 PostgreSQL / MongoDB，数据不再丢失
2. **真实短信验证**：接入阿里云/腾讯云短信服务，发送真实验证码
3. **图片上传**：支持上传真实头像，而非随机头像
4. **更多匹配维度**：身高、体重、兴趣爱好等字段
5. **匹配结果导出**：支持导出 Excel 或 PDF 匹配报告

---

Made with 💕 by 缘来是你
