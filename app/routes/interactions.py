from flask import Blueprint, request, jsonify
from sqlalchemy import select
from app.extensions import SessionLocal
from app.models import User, AuthLocal, Post, Like, Comment, Share
from app.security import auth_required

bp = Blueprint("interactions", __name__)


def _me(db, user_uuid: str) -> User | None:
    return db.execute(select(User).where(User.user_uuid == user_uuid)).scalars().first()


def _user_match_search(other: User, auth: AuthLocal | None, q: str) -> bool:

    if not q:
        return True

    text = " ".join(
        [
            (other.nombre or ""),
            (other.apellido or ""),
            (other.username or ""),
            ((auth.email if auth else "") or ""),
        ]
    ).lower()

    return q in text


@bp.get("/me/interactions")
@auth_required
def my_interactions():

    user_search = (request.args.get("user_search") or "").strip().lower()

    try:
        limit = min(int(request.args.get("limit", 20)), 50)
        offset = max(int(request.args.get("offset", 0)), 0)
    except ValueError:
        return jsonify(error="limit/offset inválidos"), 422

    with SessionLocal() as db:
        me = _me(db, request.user_uuid)

        if not me:
            return jsonify(error="Not found"), 404

        events: list[dict] = []

        like_stmt = (
            select(Like, Post, User, AuthLocal)
            .join(Post, Like.post_id == Post.id)
            .join(User, Post.user_id == User.id)
            .outerjoin(AuthLocal, AuthLocal.user_id == User.id)
            .where(Like.user_id == me.id)
        )

        for like, post, other, auth in db.execute(like_stmt).all():
            if not _user_match_search(other, auth, user_search):
                continue

            events.append(
                {
                    "type": "like",
                    "ts": like.created_at,
                    "post": {"id": post.id, "texto": post.texto},
                    "other_user": {
                        "user_uuid": other.user_uuid,
                        "nombre": other.nombre,
                        "apellido": other.apellido,
                        "username": other.username,
                        "avatar_url": (
                            f"/{other.avatar_path}" if other.avatar_path else None
                        ),
                    },
                }
            )

        comment_stmt = (
            select(Comment, Post, User, AuthLocal)
            .join(Post, Comment.post_id == Post.id)
            .join(User, Post.user_id == User.id)
            .outerjoin(AuthLocal, AuthLocal.user_id == User.id)
            .where(Comment.user_id == me.id)
        )

        for comment, post, other, auth in db.execute(comment_stmt).all():

            if not _user_match_search(other, auth, user_search):
                continue

            events.append(
                {
                    "type": "comment",
                    "ts": comment.created_at,
                    "post": {
                        "id": post.id,
                        "texto": post.texto,
                    },
                    "comment": {
                        "id": comment.id,
                        "texto": comment.texto,
                    },
                    "other_user": {
                        "user_uuid": other.user_uuid,
                        "nombre": other.nombre,
                        "apellido": other.apellido,
                        "username": other.username,
                        "avatar_url": (
                            f"/{other.avatar_path}" if other.avatar_path else None
                        ),
                    },
                }
            )

        share_stmt = (
            select(Share, Post, User, AuthLocal)
            .join(Post, Share.post_id == Post.id)
            .join(User, Share.to_user_id == User.id)
            .outerjoin(AuthLocal, AuthLocal.user_id == User.id)
            .where(Share.from_user_id == me.id)
        )

        for share, post, other, auth in db.execute(share_stmt).all():

            if not _user_match_search(other, auth, user_search):
                continue

            events.append(
                {
                    "type": "share",
                    "ts": share.created_at,
                    "post": {
                        "id": post.id,
                        "texto": post.texto,
                    },
                    "other_user": {
                        "user_uuid": other.user_uuid,
                        "nombre": other.nombre,
                        "apellido": other.apellido,
                        "username": other.username,
                        "avatar_url": (
                            f"/{other.avatar_path}" if other.avatar_path else None
                        ),
                    },
                }
            )

        events.sort(key=lambda e: e["ts"] or 0, reverse=True)

        total = len(events)
        slice_end = offset + limit
        page = events[offset:slice_end]
        next_cursor = slice_end if slice_end < total else None

        for ev in page:
            ts = ev.pop("ts", None)
            ev["created_at"] = ts.isoformat() if ts else None

        return jsonify(items=page, paging={"next_cursor": next_cursor}), 200
