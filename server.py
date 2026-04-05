from admin import admin_bp
from flask import Flask, render_template, send_from_directory, request
import os

app = Flask(__name__)

FILES_DIR = "./templates/files"
GROUPS_FILE = './groups.json'




# -------------------------
# Admin Blueprint
# -------------------------
app.register_blueprint(admin_bp)


def get_folders(path, exclude=None):
    exclude = exclude or []
    if not os.path.exists(path):
        return []
    return [
        f for f in os.listdir(path)
        if os.path.isdir(os.path.join(path, f)) and f not in exclude
    ]


# -------------------------
# Home
# -------------------------
@app.route("/")
def index():

    movies_count = len(os.listdir('./templates/files/movies'))
    series_count = len(os.listdir('./templates/files/series'))
    other_count = len(os.listdir('./templates/files/other'))  

    series_dir = os.path.join(FILES_DIR, "series")
    series_list = []

    for folder in get_folders(series_dir):
        series_list.append({
            "title": folder,
            "link": f"/files/series/{folder}",
            "logo": f"/files/series/{folder}/logo.png"
        })
    
    movies_dir = os.path.join(FILES_DIR, "movies")
    movies = []

    for folder in get_folders(movies_dir):
        movies.append({
            "title": folder,
            "link": f"/files/movies/{folder}",
            "logo": f"/files/movies/{folder}/logo.png"
        })

    other_dir = os.path.join(FILES_DIR, "other")
    other = []

    for folder in get_folders(other_dir):
        other.append({
            "title": folder,
            "link": f"/files/other/{folder}",
            "logo": f"/files/other/{folder}/logo.png"
            })
    return render_template("index.html",
    series_list=series_list, 
    movies=movies,other=other,
    movies_count=movies_count,
    series_count=series_count,
    other_count=other_count,
    other_list=other)


# -------------------------
# Movies
# -------------------------
@app.route("/movies")
def movies():
    movies_dir = os.path.join(FILES_DIR, "movies")
    movies = []

    for folder in get_folders(movies_dir):
        movies.append({
            "title": folder,
            "link": f"/files/movies/{folder}",
            "logo": f"/files/movies/{folder}/logo.png"
        })

    return render_template("movies.html", movies=movies)


# -------------------------
# Series
# -------------------------
@app.route("/series")
def series():
    series_dir = os.path.join(FILES_DIR, "series")
    series_list = []

    for folder in get_folders(series_dir):
        series_list.append({
            "title": folder,
            "link": f"/files/series/{folder}",
            "logo": f"/files/series/{folder}/logo.png"
        })

    return render_template("series.html", series_list=series_list)

# -------------------------
# Other
# -------------------------
@app.route("/other")
def other():
    other_dir = os.path.join(FILES_DIR, "other")
    other_list = []

    for folder in get_folders(other_dir):
        other_list.append({
            "title": folder,
            "link": f"/files/other/{folder}",
            "logo": f"/files/other/{folder}/logo.png"
        })

    return render_template("other.html", other_list=other_list)
# -------------------------
# Series / Movie Page
# -------------------------
@app.route("/files/<path:folder_name>")
def folder_page(folder_name):
    folder_path = os.path.join(FILES_DIR, folder_name)

    if not os.path.exists(folder_path):
        return "Not found", 404

    episode_dir = os.path.join(folder_path, "episode")
    episodes = []

    if os.path.exists(episode_dir):
        episodes = sorted(
            f for f in os.listdir(episode_dir)
            if f.lower().endswith(".mp4")
        )

    selected = request.args.get("ep", episodes[0] if episodes else None)

    desc_file = os.path.join(folder_path, "description.txt")
    description = ""
    if os.path.exists(desc_file):
        with open(desc_file, "r", encoding="utf-8") as f:
            description = f.read()

    return render_template(
        f"files/{folder_name}/index.html",
        folder_name=folder_name,
        series=folder_name.split("/")[-1],
        episodes=episodes,
        selected=selected,
        description=description
    )


# -------------------------
# Video File (PLAYER WORKS)
# -------------------------
@app.route("/files/<path:folder_name>/episode/<filename>")
def episode_file(folder_name, filename):
    return send_from_directory(
        os.path.join(FILES_DIR, folder_name, "episode"),
        filename
    )


# -------------------------
# Logo
# -------------------------
@app.route("/files/<path:folder_name>/logo.png")
def folder_logo(folder_name):
    return send_from_directory(
        os.path.join(FILES_DIR, folder_name),
        "logo.png"
    )



if __name__ == "__main__":
    app.run(debug=True,host='0.0.0.0', port=5000)
