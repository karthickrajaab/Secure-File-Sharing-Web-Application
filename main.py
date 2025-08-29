from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import RedirectResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import os

# Setup app
app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="my_super_secret_key")

# Static and templates
STATIC_DIR = "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory="templates")

# Login credentials
USERNAME = "wolf"
PASSWORD = "7925"

# Auth check
def is_logged_in(request: Request):
    return request.session.get("user") == USERNAME

# Login page
@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "msg": ""})

# Login form post
@app.post("/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    if username == USERNAME and password == PASSWORD:
        request.session["user"] = username
        return RedirectResponse("/files", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "msg": "❌ Invalid login"})

# Logout
@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=302)

# File browser (supports folders)
@app.get("/files", response_class=HTMLResponse)
@app.get("/files/{path:path}", response_class=HTMLResponse)
def file_browser(request: Request, path: str = ""):
    if not is_logged_in(request):
        return RedirectResponse("/", status_code=302)

    abs_path = os.path.join(STATIC_DIR, path)

    if not os.path.exists(abs_path) or not os.path.isdir(abs_path):
        return HTMLResponse("❌ Folder not found", status_code=404)

    items = []
    try:
        for name in os.listdir(abs_path):
            full_path = os.path.join(abs_path, name)
            rel_path = os.path.join(path, name).replace("\\", "/")
            is_file = os.path.isfile(full_path)
            items.append({
                "name": name,
                "path": rel_path,
                "is_file": is_file
            })
    except Exception as e:
        return HTMLResponse(f"❌ Error reading folder: {e}", status_code=500)

    return templates.TemplateResponse("files.html", {
        "request": request,
        "items": items,
        "current_path": path or ""
    })

# Download endpoint
@app.get("/download/{path:path}")
def download_file(request: Request, path: str):
    if not is_logged_in(request):
        return RedirectResponse("/", status_code=302)

    file_path = os.path.join(STATIC_DIR, path)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path, filename=os.path.basename(file_path))
    return HTMLResponse("❌ File not found", status_code=404)
