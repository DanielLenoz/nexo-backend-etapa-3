from flask import request, jsonify
from sqlalchemy import select
from app.extensions import SessionLocal

from app.models import User, Post, Like
from app.security import auth_required
from app.routes.posts import bp


def _me(db, user_uuid: str) -> User | None:
    return db.execute(select(User).where(User.user_uuid == user_uuid)).scalars().first()


@bp.post("/posts/<int:post_id>/like")
@auth_required
def like_post(post_id: int):
    with SessionLocal() as db:
        me = _me(db, request.user_uuid)

        if not me:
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

        like = (
            db.execute(
                select(Like).where(
                    Like.post_id == post_id,
                    Like.user_id == me.id,
                )
            )
            .scalars()
            .first()
        )

        if like:
            return jsonify(status="liked"), 200

        like = Like(post_id=post_id, user_id=me.id)
        db.add(like)
        post.likes_count += 1
        db.commit()

        return jsonify(status="liked"), 201


@bp.delete("/posts/<int:post_id>/like")
@auth_required
def unlike_post(post_id: int):
    with SessionLocal() as db:
        me = _me(db, request.user_uuid)

        if not me:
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

        like = (
            db.execute(
                select(Like).where(
                    Like.post_id == post_id,
                    Like.user_id == me.id,
                )
            )
            .scalars()
            .first()
        )

        if not like:
            return jsonify(status="unliked"), 200

        db.delete(like)

        if post.likes_count > 0:
            post.likes_count -= 1
        db.commit()

        return jsonify(status="unliked"), 200
