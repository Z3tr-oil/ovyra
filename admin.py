from flask import Blueprint, render_template, request, redirect, url_for
import os

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

FILES_DIR = "./templates/files"


@admin_bp.route("/", methods=["GET", "POST"])
def admin_panel():
    if request.method == "POST":
        # ---------- REQUIRED FIELDS ----------
        content_type = request.form.get("type")   # movie | series
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "")

        if not content_type or not name:
            return "Missing required fields (type or name)", 400

        # ---------- PATHS ----------
        # base_dir = os.path.join(FILES_DIR, content_type + "s", name)
        parent = "movies" if content_type == "movie" else "series"
        base_dir = os.path.join(FILES_DIR, parent, name)

        episode_dir = os.path.join(base_dir, "episode")

        # ---------- CREATE DIRECTORIES ----------
        os.makedirs(episode_dir, exist_ok=True)

        # ---------- SAVE DESCRIPTION ----------
        with open(os.path.join(base_dir, "description.txt"), "w", encoding="utf-8") as f:
            f.write(description)

        # ---------- SAVE LOGO ----------
        logo = request.files.get("logo")
        if logo and logo.filename:
            logo.save(os.path.join(base_dir, "logo.png"))

        # ---------- SAVE VIDEOS ----------
        for ep in request.files.getlist("episodes"):
            if ep and ep.filename:
                ep.save(os.path.join(episode_dir, ep.filename))

        # ---------- CREATE index.html ----------
        index_html_path = os.path.join(base_dir, "index.html")
        if not os.path.exists(index_html_path):
            with open(index_html_path, "w", encoding="utf-8") as f:
                f.write("""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{{ series }}</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/main.css') }}">
  <link rel="stylesheet" href="{{ url_for('static', filename='css/episodes.css') }}">
</head>
<body>

<header>
  <div class="header-container">
    <a href="/">
      <img src="{{ url_for('static', filename='logo.png') }}" class="logoHead">
    </a>
    <nav class="nav-links">
      <a href="/" class="nav-item">Home</a>
      <a href="/movies" class="nav-item">Movies</a>
      <a href="/series" class="nav-item">Series</a>
      <a href="/admin" class="nav-item admin">Admin Panel</a>
    </nav>
  </div>
</header>

<main>
  {% if selected %}
  <div class="video-container">
    <video controls>
      <source src="{{ url_for('episode_file', folder_name=folder_name, filename=selected) }}" type="video/mp4">
    </video>
  </div>
  {% endif %}

  {% if episodes %}
  <ul class="episodes-list">
    {% for ep in episodes %}
      <li>
        <a href="?ep={{ ep }}" class="{% if ep == selected %}active{% endif %}">
          {{ ep.replace('.mp4','') }}
        </a>
      </li>
    {% endfor %}
  </ul>
  {% endif %}

    {% if description %}
    <section class="description-section">
      <p class="description-text">{{ description }}</p>
    </section>
    {% endif %}
</main>

</body>
</html>""")

        return redirect(url_for("admin.admin_panel"))

    return render_template("admin.html")
