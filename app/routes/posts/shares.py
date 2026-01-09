from flask import request, jsonify

from sqlalchemy import select

from app.extensions import SessionLocal
from app.models import User, Post, Friendship, Share
from app.security import auth_required
from app.routes.posts import bp


def _me(db, user_uuid: str) -> User | None:
    return db.execute(select(User).where(User.user_uuid == user_uuid)).scalars().first()


def _norm_pair(a: int, b: int) -> tuple[int, int]:
    return (a, b) if a < b else (b, a)


@bp.post("/posts/<int:post_id>/share")
@auth_required
def share_post(post_id: int):

    data = request.get_json(silent=True) or {}

    to_user_uuid = (data.get("to_user_uuid") or "").strip()

    if not to_user_uuid:
        return jsonify(error="to_user_uuid requerido"), 400

    with SessionLocal() as db:
        me = _me(db, request.user_uuid)

        if not me:
            return jsonify(error="Not found"), 404

        if to_user_uuid == me.user_uuid:
            return jsonify(error="No puede compartirse a sí mismo"), 400

        to_user = _me(db, to_user_uuid)

        if not to_user:
            return jsonify(error="Usuario destino no encontrado"), 404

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

        low, high = _norm_pair(me.id, to_user.id)

        friendship = (
            db.execute(
                select(Friendship).where(
                    Friendship.user_low_id == low,
                    Friendship.user_high_id == high,
                )
            )
            .scalars()
            .first()
        )

        if not friendship or friendship.status != "accepted":
            return jsonify(error="Solo se puede compartir con amigos aceptados"), 403

        existing = (
            db.execute(
                select(Share).where(
                    Share.post_id == post_id,
                    Share.from_user_id == me.id,
                    Share.to_user_id == to_user.id,
                )
            )
            .scalars()
            .first()
        )

        if existing:

            return jsonify(status="shared"), 200

        s = Share(post_id=post_id, from_user_id=me.id, to_user_id=to_user.id)

        db.add(s)

        post.shares_count += 1

        db.commit()

        return jsonify(status="shared"), 201
