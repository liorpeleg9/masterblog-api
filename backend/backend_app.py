from flask import request
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route('/api/posts', methods=['GET', 'POST'])
def posts():
    if request.method == "GET":
        sort_field = request.args.get("sort")
        direction = request.args.get("direction", "asc")

        # No sorting requested → return as-is
        if not sort_field:
            return jsonify(POSTS), 200

        if sort_field not in {"title", "content"}:
            return jsonify({"message": "Invalid sort field."}), 400

        if direction not in {"asc", "desc"}:
            return jsonify({"message": "Invalid sort direction."}), 400

        reverse = direction == "desc"
        sorted_posts = sorted(POSTS, key=lambda p: p[sort_field].lower(), reverse=reverse)
        return jsonify(sorted_posts), 200
    # POST: add a new post
    data = request.get_json(silent=True) or {}

    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()

    missing = []
    if not title:
        missing.append("title")
    if not content:
        missing.append("content")

    if missing:
        return jsonify({
            "message": "Missing required field(s).",
            "missing": missing
        }), 400

    new_id = max((p["id"] for p in POSTS), default=0) + 1
    new_post = {"id": new_id, "title": title, "content": content}
    POSTS.append(new_post)

    return jsonify(new_post), 201

@app.route("/api/posts/<int:post_id>", methods=["GET", "DELETE"])
def post_by_id(post_id: int):
    """
    Get or delete a single post by id.

    GET: return the post.
    DELETE: delete the post.
    """
    post = next((p for p in POSTS if p["id"] == post_id), None)

    if post is None:
        return jsonify({"message": "Post not found."}), 404

    if request.method == "GET":
        return jsonify(post), 200

    # DELETE
    POSTS.remove(post)
    return jsonify({"message": "Post deleted."}), 200


@app.route("/api/posts/<int:post_id>", methods=["PUT"])
def update_post(post_id: int):
    """Update an existing blog post by id (title/content are optional)."""
    post = next((p for p in POSTS if p["id"] == post_id), None)
    if post is None:
        return jsonify({"message": "Post not found."}), 404

    data = request.get_json(silent=True) or {}

    # Only update fields that were provided
    if "title" in data:
        post["title"] = data["title"]
    if "content" in data:
        post["content"] = data["content"]

    return jsonify(post), 200

@app.route("/api/posts/search", methods=["GET"])
def search_posts():
    """
    Search posts by title and/or content.

    Query params:
        title: filter posts containing this in the title
        content: filter posts containing this in the content

    Returns:
        A list of matching posts.
    """
    title_query = request.args.get("title", "").lower()
    content_query = request.args.get("content", "").lower()

    results = POSTS

    if title_query:
        results = [p for p in results if title_query in p["title"].lower()]

    if content_query:
        results = [p for p in results if content_query in p["content"].lower()]

    return jsonify(results), 200



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
