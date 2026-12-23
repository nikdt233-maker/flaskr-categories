import sqlite3
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flaskr.auth import login_required
from flaskr.db import get_db

bp = Blueprint("category", __name__, url_prefix="/categories")


@bp.route("/", methods=("GET",))
def index():
    db = get_db()
    categories = db.execute(
        "SELECT c.id, c.name, COUNT(p.id) AS post_count"
        " FROM category c"
        " LEFT JOIN post p ON p.category_id = c.id"
        " GROUP BY c.id, c.name"
        " ORDER BY c.name"
    ).fetchall()
    return render_template("category/index.html", categories=categories)


@bp.route("/create", methods=("POST",))
@login_required
def create():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Введите название категории.")
        return redirect(url_for("category.index"))

    db = get_db()
    try:
        db.execute("INSERT INTO category (name) VALUES (?)", (name,))
        db.commit()
    except sqlite3.IntegrityError:
        flash(f"Категория «{name}» уже существует.")
    return redirect(url_for("category.index"))


@bp.route("/<int:id>/rename", methods=("POST",))
@login_required
def rename(id):
    name = request.form.get("name", "").strip()
    if not name:
        flash("Новое название категории не может быть пустым.")
        return redirect(url_for("category.index"))

    db = get_db()
    existing = db.execute(
        "SELECT id FROM category WHERE id = ?", (id,)
    ).fetchone()
    if existing is None:
        flash("Категория не найдена.")
        return redirect(url_for("category.index"))

    try:
        db.execute(
            "UPDATE category SET name = ? WHERE id = ?", (name, id)
        )
        db.commit()
    except sqlite3.IntegrityError:
        flash(f"Категория «{name}» уже существует.")
    return redirect(url_for("category.index"))


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    db = get_db()
    row = db.execute(
        "SELECT COUNT(*) AS cnt FROM post WHERE category_id = ?", (id,)
    ).fetchone()

    if row["cnt"] > 0:
        flash("Нельзя удалить категорию, пока к ней относятся публикации.")
        return redirect(url_for("category.index"))

    db.execute("DELETE FROM category WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("category.index"))
