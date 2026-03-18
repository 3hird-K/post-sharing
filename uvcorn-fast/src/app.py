from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from sqlalchemy import select
# from src.schemas import Post
from src.database import create_db_and_tables, get_async_session, Post as PostModel
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from src.images import imagekit
import shutil
import os
import uuid
import tempfile

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/upload")
async def upload_file(
    title: str = Form(...),
    description: str = Form(...),
    file: UploadFile = File(...),           
    session: AsyncSession = Depends(get_async_session)
):
    
    temp_file_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)
        
        with open(temp_file_path, "rb") as f:
            upload_result = imagekit.files.upload(
                file=f,
                file_name=file.filename,
                use_unique_file_name=True,
                tags=["backend-upload"]
            )
        
        if upload_result:
            post = PostModel(
                title=title,
                description=description,
                url=upload_result.url,
                file_name=upload_result.name,
                file_type="video" if file.content_type.startswith("video/") else "image"
            )

            session.add(post)
            await session.commit()
            await session.refresh(post)
            return {"message": "File uploaded successfully", "post_id": post.id}  
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        
        
        
 


      

@app.get("/feed")
async def get_posts(session: AsyncSession = Depends(get_async_session)):
    posts = await session.execute(select(PostModel).order_by(PostModel.created_at.desc()))
    return posts.scalars().all()    
    # posts = 