from flask import Blueprint, Response, abort, redirect, render_template, request, session

from pc_app.db import run_query
from pc_app.image_utils import TRANSPARENT_PNG


public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def index():
    return render_template("dashboard.html")


@public_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        session["user_id"] = 1
        session["username"] = username
        _ = password
        return redirect("/")
    return render_template("register.html")


@public_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        session["user_id"] = 1
        session["username"] = username
        _ = password
        return redirect("/")
    return render_template("login.html")


@public_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@public_bp.route("/component-image/<int:component_id>")
def component_image(component_id):
    row = run_query(
        "SELECT image_data, image_mime FROM components WHERE id=%s",
        (component_id,),
        fetch="one",
    )
    if not row:
        abort(404)

    image_data, image_mime = row
    if image_data:
        return Response(image_data, mimetype=image_mime or "application/octet-stream")

    # Always serve from DB. If no image exists yet, return a tiny transparent image.
    return Response(TRANSPARENT_PNG, mimetype="image/png")


@public_bp.route("/components/<category>")
def components(category):
    data = run_query(
        "SELECT id, name, category, socket, price, image FROM components WHERE category=%s",
        (category,),
    )
    return render_template("components.html", data=data)


@public_bp.route("/add_to_cart/<int:component_id>")
def add_to_cart(component_id):
    if "user_id" not in session:
        session["user_id"] = 1

    run_query(
        "INSERT INTO cart (userid, component_id) VALUES (%s, %s)",
        (session["user_id"], component_id),
        fetch="none",
        commit=True,
    )
    return redirect("/cart")


@public_bp.route("/cart")
def cart():
    if "user_id" not in session:
        session["user_id"] = 1

    items = run_query(
        """
        SELECT components.id, components.name, components.category, components.socket, components.price, components.image
        FROM components
        JOIN cart ON components.id = cart.component_id
        WHERE cart.userid=%s
        """,
        (session["user_id"],),
    )
    total = sum(int(item[4]) for item in items)
    return render_template("cart.html", items=items, total=total)


@public_bp.route("/recommend", methods=["GET", "POST"])
def recommend():
    categories = ["CPU", "GPU", "Motherboard", "RAM", "Storage", "PSU", "Case"]
    presets = {
        "gaming": {
            "GPU": 0.35,
            "CPU": 0.25,
            "Motherboard": 0.1,
            "RAM": 0.1,
            "Storage": 0.1,
            "PSU": 0.05,
            "Case": 0.05,
        },
        "workstation": {
            "CPU": 0.35,
            "GPU": 0.25,
            "Motherboard": 0.1,
            "RAM": 0.15,
            "Storage": 0.1,
            "PSU": 0.03,
            "Case": 0.02,
        },
        "office": {
            "CPU": 0.25,
            "GPU": 0.1,
            "Motherboard": 0.15,
            "RAM": 0.2,
            "Storage": 0.2,
            "PSU": 0.05,
            "Case": 0.05,
        },
    }

    if request.method == "POST":
        budget = int(request.form.get("budget", 30000))
        usecase = request.form.get("usecase", "gaming")
        alloc = presets.get(usecase, presets["gaming"])

        build = []
        total = 0

        for category in categories:
            pct = alloc.get(category, 0.1)
            cat_budget = max(1, int(budget * pct))

            row = run_query(
                """
                SELECT id, name, category, socket, price, image
                FROM components
                WHERE category=%s AND price <= %s
                ORDER BY price DESC
                LIMIT 1
                """,
                (category, cat_budget),
                fetch="one",
            )

            if not row:
                row = run_query(
                    """
                    SELECT id, name, category, socket, price, image
                    FROM components
                    WHERE category=%s
                    ORDER BY price ASC
                    LIMIT 1
                    """,
                    (category,),
                    fetch="one",
                )

            if row:
                build.append(row)
                total += int(row[4])

        saved = session.get("saved_builds", [])
        saved.append({"build": build, "total": total, "usecase": usecase})
        session["saved_builds"] = saved

        return render_template("saved_builds.html", saved_builds=saved)

    return render_template("dashboard.html")


@public_bp.route("/saved_builds")
def view_saved_builds():
    saved = session.get("saved_builds", [])
    return render_template("saved_builds.html", saved_builds=saved)
