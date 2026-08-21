from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import aiofiles
import os

app = FastAPI(title="NMIXX Video Hub ohh")

# 建立必要的資料夾
os.makedirs("uploads", exist_ok=True)
os.makedirs("static", exist_ok=True)

# 掛載靜態資源與影片資料夾 (StaticFiles 原生支援影片串流播放 Range requests)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    # 支援的副檔名清單
    allowed_ext = ('.mp4', '.webm', '.ogg', '.mov', '.avi', '.mkv', '.flv')
    
    # 讀取時，先把檔名轉成小寫再來判斷，這樣 .MP4 或 .MOV 就能順利顯示了
    videos = [f for f in os.listdir("uploads") if f.lower().endswith(allowed_ext)]
    
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={"videos": videos}
    )

@app.post("/upload/")
async def upload_video(file: UploadFile = File(...)):
    file_path = f"uploads/{file.filename}"
    
    # 採用非同步分塊寫入，支援超大檔案，避免記憶體溢出
    async with aiofiles.open(file_path, 'wb') as out_file:
        while content := await file.read(1024 * 1024):  # 每次讀寫 1MB
            await out_file.write(content)
            
    return {"filename": file.filename, "message": "上傳成功！NMIXX 收到你的影片了！"}
