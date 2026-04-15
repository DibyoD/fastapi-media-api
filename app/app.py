import uuid

from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import tempfile
import shutil
import os


from database.database import getDB
from database.schemas.post import Post
from database.schemas.user import User
from app.auth import hash_password, verify_password, create_access_token
from app.images_upload import imagekit
from app.dependencies import get_current_user
from models.user import AuthRequest, UserOut

app = FastAPI()

@app.post("/auth/signup")
async  def signup(data: AuthRequest, session: AsyncSession = Depends(getDB)):
    user = User(
        email = data.email,
        password = hash_password(data.password)
    )

    session.add(user)
    await session.commit()
    await session.refresh(user)

    token = create_access_token({"user_id": str(user.id)})

    return {
        'detail': "Successfully signed in.",
        "access_token": token
    }

@app.post("/auth/signin")
async def signin(data: AuthRequest, session: AsyncSession = Depends(getDB)):
    result = await session.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user and not verify_password(data.password, user.password):
        raise HTTPException(status_code=404, detail="User not found.")

    token = create_access_token({"user_id": str(user.id)})

    return {
        "detail": "Successfully logged in.",
        "access_token": token,
    }

@app.get("/user/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):

    return user


@app.post("/upload")
async def upload_file(
        file: UploadFile = File(),
        caption: str = Form(""),
        user: User = Depends(get_current_user),
        session: AsyncSession = Depends(getDB)
):
    try:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            shutil.copyfileobj(file.file, tmp)
            temp_path = tmp.name

            response = imagekit.files.upload(
                file=open(temp_path, "rb"),
                file_name=file.filename,
                folder="/media-api",
                tags=["backend-upload"]
            )
            post = Post(
                caption = caption,
                url= response.url,
                file_type="image" if response.file_type == "image" else "video",
                file_name=response.name,
                user_id=user.id
            )
            session.add(post)
            await session.commit()
            await session.refresh(post)

    except Exception as e:
        return HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        file.file.close()



    return {"details": "Post added successfully."}


@app.get('/feed')
async def get_feed(
        user: User = Depends(get_current_user),
        session: AsyncSession = Depends(getDB)
):
    result = await session.execute(select(Post).where(Post.user_id == user.id).order_by(Post.created_at.desc()))
    posts = result.scalars().all()

    return {
        'posts': posts
    }


@app.delete("/post/{post_id}")
async def delete_post(
        post_id: str,
        user: User = Depends(get_current_user),
        session: AsyncSession = Depends(getDB)):
    try:
        post_uuid = uuid.UUID(post_id)

        result = await session.execute(select(Post).where(Post.id == post_uuid))
        post = result.scalar_one_or_none()

        if not post:
            HTTPException(status_code=404, detail="Post not found.")

        if post.user_id != user.id:
            raise HTTPException(status_code=403, detail="Unauthorized")

        await  session.delete(post)
        await session.commit()

        return {'detail': "Post deleted successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))