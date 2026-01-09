import os
import uuid
import datetime as dt
from flask import request, jsonify
from sqlalchemy import select
from config import Settings
from app.extensions import SessionLocal
from app.models import User, Post
from app.security import auth_required
from app.routes.posts import bp
from app.models import User, Post, Like


def _me(db, user_uuid: str) -> User | None:
    return db.execute(select(User).where(User.user_uuid == user_uuid)).scalars().first()


def _save_post_image(file) -> str:
    if not file.mimetype or not file.mimetype.startswith("image/"):
        raise ValueError("MIME no permitido")

    ext = (os.path.splitext(file.filename)[1] or "").lower()
    if ext not in [".jpg", ".jpeg", ".png", ".gif", ".webp"]:
        raise ValueError("Extensión no permitida")

    max_bytes = Settings.MAX_AVATAR_MB * 1024 * 1024

    content_len = request.content_length or 0

    if content_len > max_bytes:
        raise ValueError("Archivo excede tamaño máximo")

    today = dt.date.today()
    rel_dir = os.path.join(Settings.UPLOAD_ROOT, f"{today.year}", f"{today.month:02d}")
    os.makedirs(rel_dir, exist_ok=True)

    filename = f"{uuid.uuid4()}{ext}"
    rel_path = os.path.join(rel_dir, filename)

    file.save(rel_path)
    return rel_path.replace("\\", "/")


def _serialize_post(db, post: Post, user: User | None):
    author = db.execute(select(User).where(User.id == post.user_id)).scalars().first()

    if not author:
        raise RuntimeError("Autor no encontrado para el post")

    liked_by_me = False
    if user is not None:
        liked = db.execute(
            select(Like.id).where(
                Like.post_id == post.id,
                Like.user_id == user.id,
            )
        ).first()
        liked_by_me = liked is not None

    return {
        "id": post.id,
        "author": {
            "user_uuid": author.user_uuid,
            "nombre": author.nombre,
            "apellido": author.apellido,
            "username": author.username,
            "avatar_url": f"/{author.avatar_path}" if author.avatar_path else None,
        },
        "created_at": post.created_at.isoformat() if post.created_at else None,
        "texto": post.texto,
        "imagen_url": f"/{post.imagen_path}" if post.imagen_path else None,
        "counts": {
            "likes": post.likes_count,
            "comments": post.comments_count,
            "shares": post.shares_count,
        },
        "liked_by_me": liked_by_me,
    }


@bp.post("/posts")
@auth_required
def create_post():

    texto = request.form.get("texto", "").strip()

    if not texto:
        return jsonify(error="texto requerido"), 400

    imagen_rel = None

    if "imagen" in request.files and request.files["imagen"].filename:
        try:
            imagen_rel = _save_post_image(request.files["imagen"])
        except ValueError as e:
            return jsonify(error=str(e)), 422

    with SessionLocal() as db:
        u = _me(db, request.user_uuid)

        if not u:
            return jsonify(error="Not found"), 404

    p = Post(
        user_id=u.id,
        texto=texto,
        imagen_path=imagen_rel,
    )

    db.add(p)
    db.commit()
    db.refresh(p)
    return jsonify(_serialize_post(db, p, u)), 201


@bp.get("/posts/<int:post_id>")
@auth_required
def get_post(post_id: int):
    with SessionLocal() as db:
        u = _me(db, request.user_uuid)

        stmt = select(Post).where(
            Post.id == post_id,
            Post.is_deleted == False,
        )

        p = db.execute(stmt).scalars().first()

        if not p:
            return jsonify(error="Post no encontrado"), 404

        return jsonify(_serialize_post(db, p, u)), 200


@bp.patch("/posts/<int:post_id>")
@auth_required
def update_post(post_id: int):
    with SessionLocal() as db:
        u = _me(db, request.user_uuid)

        if not u:
            return jsonify(error="Not found"), 404

        p = (
            db.execute(
                select(Post).where(
                    Post.id == post_id,
                    Post.is_deleted == False,
                )
            )
            .scalars()
            .first()
        )

        if not p:
            return jsonify(error="Post no encontrado"), 404

        if p.user_id != u.id:
            return jsonify(error="Solo el autor puede editar"), 403

        texto = request.form.get("texto", None)

        if texto is not None:
            texto = texto.strip()
        if not texto:
            return jsonify(error="texto no puede ser vacío"), 422
        p.texto = texto

        if "imagen" in request.files and request.files["imagen"].filename:
            try:
                imagen_rel = _save_post_image(request.files["imagen"])
            except ValueError as e:
                return jsonify(error=str(e)), 422
        p.imagen_path = imagen_rel

        db.commit()
        db.refresh(p)

        return jsonify(status="ok"), 200


@bp.delete("/posts/<int:post_id>")
@auth_required
def delete_post(post_id: int):
    with SessionLocal() as db:
        u = _me(db, request.user_uuid)

        if not u:
            return jsonify(error="Not found"), 404

        p = db.execute(select(Post).where(Post.id == post_id)).scalars().first()

        if not p:
            return jsonify(error="Post no encontrado"), 404

        if p.user_id != u.id:
            return jsonify(error="Solo el autor puede borrar"), 403

        if p.is_deleted:
            return jsonify(status="already_deleted"), 200

        p.is_deleted = True
        db.commit()
        return jsonify(status="deleted"), 200


@bp.get("/users/<user_uuid>/posts")
@auth_required
def my_posts(user_uuid):
    if user_uuid == "me":
        user_uuid = request.user_uuid

    with SessionLocal() as db:
        u = _me(db, request.user_uuid)

        if not u:
            return jsonify(error="Not found"), 404

        stmt = (
            select(Post)
            .where(
                Post.user_id == u.id,
                Post.is_deleted == False,
            )
            .order_by(Post.created_at.desc())
        )

        posts = db.execute(stmt).scalars().all()

        items = [_serialize_post(db, p, u) for p in posts]
        return jsonify(items=items), 200


@bp.get("/posts")
@auth_required
def feed_global():

    try:
        limit = min(int(request.args.get("limit", 20)), 50)
        offset = max(int(request.args.get("offset", 0)), 0)
    except ValueError:
        return jsonify(error="limit/offset inválidos"), 422

    with SessionLocal() as db:
        me = _me(db, request.user_uuid)

        stmt = (
            select(Post)
            .where(Post.is_deleted == False)
            .order_by(Post.created_at.desc())
            .limit(limit + 1)
            .offset(offset)
        )
        rows = db.execute(stmt).scalars().all()

        has_more = len(rows) > limit
        posts = rows[:limit]

        items = [_serialize_post(db, p, me) for p in posts]
        next_cursor = offset + limit if has_more else None

        return jsonify(items=items, paging={"next_cursor": next_cursor}), 200
