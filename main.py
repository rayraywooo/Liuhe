from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
import secrets
import os
from datetime import datetime
import re

app = FastAPI(title="缘来是你 - 智能相亲匹配平台")

# CORS 配置（允许前端跨域访问，生产环境建议限制域名）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 从环境变量读取配置
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "blind_date_admin_secret_token_2026")

# 内存数据库（Render 免费版长期运行可用；如需 Vercel 请配合 Upstash Redis）
persons_db: List[dict] = []
tokens_db: dict = {}

# ========== 数据模型 ==========
class Person(BaseModel):
    id: str
    name: str
    gender: str
    age: int
    job: str
    city: str
    education: str
    income: str
    requirements: str = ""
    bio: str = ""
    register_time: str
    avatar: str

class AdminLogin(BaseModel):
    password: str

class GenerateToken(BaseModel):
    admin_token: str

class VerifyRequest(BaseModel):
    token: str
    phone: str

# ========== API 路由 ==========

@app.get("/api/health")
def health_check():
    return {"status": "ok", "time": datetime.now().isoformat()}

@app.post("/api/admin/login")
def admin_login(data: AdminLogin):
    if data.password == ADMIN_PASSWORD:
        return {"success": True, "admin_token": ADMIN_TOKEN}
    raise HTTPException(status_code=401, detail="密码错误")

@app.get("/api/persons")
def get_persons(token: Optional[str] = None, x_admin_token: Optional[str] = Header(None)):
    # 管理员直接访问
    if x_admin_token == ADMIN_TOKEN:
        return {"persons": persons_db, "role": "admin"}
    # 普通用户需验证 token
    if not token:
        raise HTTPException(status_code=403, detail="缺少访问凭证，请通过分享链接访问")
    if token not in tokens_db:
        raise HTTPException(status_code=403, detail="无效链接")
    if tokens_db[token]["used"]:
        raise HTTPException(status_code=403, detail="该链接已被使用，无法二次访问")
    return {"persons": persons_db, "role": "guest"}

@app.post("/api/persons")
def add_person(person: Person, x_admin_token: Optional[str] = Header(None)):
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="无权限，请先登录管理员账号")
    persons_db.append(person.dict())
    return {"success": True, "id": person.id}

@app.delete("/api/persons/{person_id}")
def delete_person(person_id: str, x_admin_token: Optional[str] = Header(None)):
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="无权限")
    global persons_db
    original_len = len(persons_db)
    persons_db = [p for p in persons_db if p["id"] != person_id]
    if len(persons_db) == original_len:
        raise HTTPException(status_code=404, detail="人员不存在")
    return {"success": True}

@app.post("/api/tokens")
def generate_token(data: GenerateToken):
    if data.admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="无权限")
    token = secrets.token_urlsafe(16)
    tokens_db[token] = {
        "token": token,
        "phone": None,
        "used": False,
        "created_at": datetime.now().isoformat(),
        "used_at": None
    }
    return {"token": token}

@app.post("/api/verify")
def verify_token(data: VerifyRequest):
    if data.token not in tokens_db:
        raise HTTPException(status_code=400, detail="无效链接")
    if tokens_db[data.token]["used"]:
        raise HTTPException(status_code=400, detail="该链接已被使用，无法二次访问，请联系管理员重新获取")
    if not re.match(r'^1[3-9]\d{9}$', data.phone):
        raise HTTPException(status_code=400, detail="手机号格式错误")

    tokens_db[data.token]["used"] = True
    tokens_db[data.token]["phone"] = data.phone
    tokens_db[data.token]["used_at"] = datetime.now().isoformat()
    return {"success": True, "message": "验证通过"}

@app.get("/api/tokens/{token}")
def check_token(token: str):
    if token not in tokens_db:
        return {"valid": False, "used": False, "message": "链接不存在"}
    return {
        "valid": not tokens_db[token]["used"],
        "used": tokens_db[token]["used"],
        "message": "链接有效" if not tokens_db[token]["used"] else "链接已被使用"
    }

@app.get("/api/stats")
def get_stats():
    male = len([p for p in persons_db if p["gender"] == "男"])
    female = len([p for p in persons_db if p["gender"] == "女"])
    return {"total": len(persons_db), "male": male, "female": female}

# ========== 静态文件服务（托管前端页面） ==========
# 生产环境：index.html 放在 static/ 目录下
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

# 如果直接访问根路径，返回 index.html
@app.get("/{path:path}")
def serve_spa(path: str):
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "缘来是你后端运行中", "docs": "/docs"}
