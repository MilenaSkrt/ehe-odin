from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from database import SessionLocal, engine
from sqlalchemy.orm import Session
from routers import submissions
from auth_utils import get_current_user
from models import User, Group, Module, Task
import models
from routers.auth import router as auth_router

# Создаем таблицы в БД (если их нет)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="StudyM - Образовательная платформа")

# Подключаем статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")

# Подключаем роутеры
app.include_router(submissions.router)
app.include_router(auth_router)

# Подключаем шаблоны
templates = Jinja2Templates(directory="templates")

# ========== ЭНДПОИНТЫ ДЛЯ СТРАНИЦ ==========

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/tryyourself", response_class=HTMLResponse)
async def tryyourself(request: Request):
    return templates.TemplateResponse("tryyourself.html", {"request": request})

@app.get("/physics", response_class=HTMLResponse)
async def physics(request: Request):
    return templates.TemplateResponse("physics.html", {"request": request})

@app.get("/theory", response_class=HTMLResponse)
async def theory(request: Request):
    return templates.TemplateResponse("theory.html", {"request": request})

@app.get("/theory/{theory_id}", response_class=HTMLResponse)
async def theory_detail(request: Request, theory_id: str):
    return templates.TemplateResponse("theory_detail.html", {"request": request, "theory_id": theory_id})

# ========== ДОБАВЬ ЭТИ ДВЕ СТРОЧКИ ДЛЯ СТРАНИЦ ВХОДА И РЕГИСТРАЦИИ ==========
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

# ========== API ЭНДПОИНТ ДЛЯ ПОЛУЧЕНИЯ ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ ==========

@app.get("/api/user/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Получить информацию о текущем пользователе (для фронтенда)"""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "group_id": current_user.group_id,
        "status": current_user.status
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)