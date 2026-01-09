from flask import Blueprint

bp = Blueprint("posts", __name__)

from app.routes.posts import crud
from app.routes.posts import likes
from app.routes.posts import comments
from app.routes.posts import shares
