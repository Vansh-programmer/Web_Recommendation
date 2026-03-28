import os

from flask import Blueprint, redirect, render_template, request, session

from pc_app.config import get_settings
from pc_app.db import run_query


admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    settings = get_settings()

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == settings["ADMIN_USERNAME"] and password == settings["ADMIN_PASSWORD"]:
            session["is_admin"] = True
            return redirect("/admin/components")

        return render_template("admin_login.html", error="Invalid admin credentials")

    return render_template("admin_login.html")


@admin_bp.route("/admin/components")
def admin_components():
    if not session.get("is_admin"):
        return redirect("/admin/login")

    components_data = run_query(
        "SELECT id, name, category, socket, price, image FROM components ORDER BY category, name"
    )
    return render_template(
        "admin_components.html",
        components=components_data,
        total_components=len(components_data),
    )


@admin_bp.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("is_admin"):
        return redirect("/admin/login")
    return render_template("admin_dashboard.html")


@admin_bp.route("/admin/add_component", methods=["POST"])
def add_component():
    if not session.get("is_admin"):
        return redirect("/admin/login")

    name = request.form.get("name")
    category = request.form.get("category")
    socket = request.form.get("socket", "")
    price = request.form.get("price")

    image_name = None
    image_data = None
    image_mime = None

    if "image" in request.files and request.files["image"].filename:
        image_file = request.files["image"]
        if image_file.mimetype and not image_file.mimetype.startswith("image/"):
            return redirect("/admin/components")
        image_name = os.path.basename(image_file.filename)
        image_data = image_file.read()
        image_mime = image_file.mimetype or "application/octet-stream"

    run_query(
        """
        INSERT INTO components (name, category, socket, price, image, image_data, image_mime)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (name, category, socket, price, image_name, image_data, image_mime),
        fetch="none",
        commit=True,
    )
    return redirect("/admin/components")


@admin_bp.route("/admin/update_component/<int:comp_id>", methods=["POST"])
def update_component(comp_id):
    if not session.get("is_admin"):
        return redirect("/admin/login")

    name = request.form.get("name")
    category = request.form.get("category")
    socket = request.form.get("socket", "")
    price = request.form.get("price")

    run_query(
        "UPDATE components SET name=%s, category=%s, socket=%s, price=%s WHERE id=%s",
        (name, category, socket, price, comp_id),
        fetch="none",
        commit=True,
    )
    return redirect("/admin/components")


@admin_bp.route("/admin/delete_component/<int:comp_id>", methods=["POST"])
def delete_component(comp_id):
    if not session.get("is_admin"):
        return redirect("/admin/login")

    run_query(
        "DELETE FROM components WHERE id=%s",
        (comp_id,),
        fetch="none",
        commit=True,
    )
    return redirect("/admin/components")


@admin_bp.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect("/")
