from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort

from flaskr.auth import login_required
from flaskr.db import get_db

bp = Blueprint("blog", __name__)


def get_categories():
    return get_db().execute(
        "SELECT id, name FROM category ORDER BY name"
    ).fetchall()


@bp.route("/")
def index():
    db = get_db()
    selected_category = request.args.get("category_id", type=int)
    categories = get_categories()

    base_sql = (
        "SELECT p.id, p.title, p.body, p.created, p.author_id,"
        " p.category_id, u.username, c.name AS category_name"
        " FROM post p"
        " JOIN user u ON p.author_id = u.id"
        " JOIN category c ON p.category_id = c.id"
    )
    if selected_category is not None:
        posts = db.execute(
            base_sql + " WHERE p.category_id = ? ORDER BY p.created DESC",
            (selected_category,),
        ).fetchall()
    else:
        posts = db.execute(base_sql + " ORDER BY p.created DESC").fetchall()

    return render_template(
        "blog/index.html",
        posts=posts,
        categories=categories,
        selected_category=selected_category,
    )


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    categories = get_categories()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "")
        category_id = request.form.get("category_id", type=int)
        error = None

        if not title:
            error = "Title is required."
        elif category_id is None or get_db().execute(
            "SELECT id FROM category WHERE id = ?", (category_id,)
        ).fetchone() is None:
            error = "Выберите существующую категорию."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO post (title, body, author_id, category_id)"
                " VALUES (?, ?, ?, ?)",
                (title, body, g.user["id"], category_id),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html", categories=categories)


def get_post(id, check_author=True):
    post = get_db().execute(
        "SELECT p.id, p.title, p.body, p.created, p.author_id,"
        " p.category_id, u.username, c.name AS category_name"
        " FROM post p"
        " JOIN user u ON p.author_id = u.id"
        " JOIN category c ON p.category_id = c.id"
        " WHERE p.id = ?",
        (id,),
    ).fetchone()

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post["author_id"] != g.user["id"]:
        abort(403)

    return post


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    post = get_post(id)
    categories = get_categories()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "")
        category_id = request.form.get("category_id", type=int)
        error = None

        if not title:
            error = "Title is required."
        elif category_id is None or get_db().execute(
            "SELECT id FROM category WHERE id = ?", (category_id,)
        ).fetchone() is None:
            error = "Выберите существующую категорию."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE post SET title = ?, body = ?, category_id = ?"
                " WHERE id = ?",
                (title, body, category_id, id),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template(
        "blog/update.html", post=post, categories=categories
    )


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))
