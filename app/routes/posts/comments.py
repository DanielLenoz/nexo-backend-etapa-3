from flask import request, jsonify
from sqlalchemy import select

from app.extensions import SessionLocal
from app.models import User, Post, Comment

from app.security import auth_required
from app.routes.posts import bp


def _me(db, user_uuid: str) -> User | None:
    return db.execute(select(User).where(User.user_uuid == user_uuid)).scalars().first()


def _serialize_comment(db, comment: Comment):
    author = (
        db.execute(select(User).where(User.id == comment.user_id)).scalars().first()
    )

    return {
        "id": comment.id,
        "texto": comment.texto,
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
        "author": {
            "user_uuid": author.user_uuid,
            "nombre": author.nombre,
            "apellido": author.apellido,
            "username": author.username,
            "avatar_url": (
                f"/{author.avatar_path}" if author and author.avatar_path else None
            ),
        },
    }


@bp.get("/posts/<int:post_id>/comments")
@auth_required
def list_comments(post_id: int):
    with SessionLocal() as db:
        post = (
            db.execute(
                select(Post).where(
                    Post.id == post_id,
                    Post.is_deleted == False,
                )
            )
            .scalars()
            .first()
        )

        if not post:
            return jsonify(error="Post no encontrado"), 404

        stmt = (
            select(Comment)
            .where(Comment.post_id == post_id)
            .order_by(Comment.created_at.asc())
        )

        rows = db.execute(stmt).scalars().all()

        items = [_serialize_comment(db, c) for c in rows]
        return jsonify(items=items), 200


@bp.post("/posts/<int:post_id>/comments")
@auth_required
def create_comment(post_id: int):

    data = request.get_json(silent=True) or {}

    texto = (data.get("texto") or "").strip()

    if not texto:
        return jsonify(error="texto requerido"), 400

    with SessionLocal() as db:
        u = _me(db, request.user_uuid)

        if not u:
            return jsonify(error="Not found"), 404

        post = (
            db.execute(
                select(Post).where(
                    Post.id == post_id,
                    Post.is_deleted == False,
                )
            )
            .scalars()
            .first()
        )

        if not post:
            return jsonify(error="Post no encontrado"), 404

        c = Comment(post_id=post_id, user_id=u.id, texto=texto)

        db.add(c)

        post.comments_count += 1

        db.commit()
        db.refresh(c)

        return jsonify(_serialize_comment(db, c)), 201


@bp.delete("/posts/<int:post_id>/comments/<int:comment_id>")
@auth_required
def delete_comment(post_id: int, comment_id: int):

    with SessionLocal() as db:
        u = _me(db, request.user_uuid)

        if not u:

            return jsonify(error="Not found"), 404

        post = (
            db.execute(
                select(Post).where(
                    Post.id == post_id,
                )
            )
            .scalars()
            .first()
        )

        if not post:
            return jsonify(error="Post no encontrado"), 404

        c = (
            db.execute(
                select(Comment).where(
                    Comment.id == comment_id,
                    Comment.post_id == post_id,
                )
            )
            .scalars()
            .first()
        )

        if not c:
            return jsonify(error="Comentario no encontrado"), 404

        if c.user_id != u.id:
            return jsonify(error="Solo el autor puede borrar el comentario"), 403

        db.delete(c)
        if post.comments_count > 0:
            post.comments_count -= 1

        db.commit()

        return jsonify(status="deleted"), 200
