from flask import Flask, render_template, request, redirect, url_for, abort, session, jsonify, flash
from werkzeug.exceptions import NotFound
from werkzeug.utils import secure_filename
from models import db, Post, BlogStats
from config import Config
from document_converter import converter
import re
import os


def slugify(text):
    text = re.sub(r'[^\w\s-]', '', text.lower())
    return re.sub(r'[-\s]+', '-', text).strip('-')




def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        # Create upload directory if it doesn't exist
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    def allowed_file(filename):
        from pathlib import Path
        return '.' in filename and Path(filename).suffix.lower() in app.config['ALLOWED_EXTENSIONS']
    
    @app.context_processor
    def inject_globals():
        return {"is_admin": session.get("is_admin", False)}

    @app.get("/")
    def index():
        posts = Post.query.order_by(Post.created_at.desc()).all()
        return render_template("index.html", posts=posts)

    @app.get("/post/<slug>")
    def post_detail(slug):
        post = Post.query.filter_by(slug=slug).first()
        if not post:
            raise NotFound()
        
        # Increment view count
        post.increment_views()
        
        # Get related posts (same as current implementation for now)
        related_posts = Post.query.filter(Post.id != post.id).limit(3).all()
        
        return render_template("post.html", post=post, related_posts=related_posts)

    @app.get("/admin")
    def admin():
        if not session.get("is_admin"):
            return render_template("admin.html", mode="login")
        
        # Get blog statistics
        stats = BlogStats.get_stats()
        stats.update_stats()
        
        # Get recent posts for management
        recent_posts = Post.query.order_by(Post.created_at.desc()).limit(5).all()
        
        return render_template("admin.html", mode="editor", stats=stats, recent_posts=recent_posts)

    @app.get("/admin/manage")
    def manage_posts():
        if not session.get("is_admin"):
            return redirect(url_for("admin"))
        
        all_posts = Post.query.order_by(Post.created_at.desc()).all()
        return render_template("manage_posts.html", posts=all_posts)

    @app.post("/login")
    def login():
        password = request.form.get("password", "")
        if password == app.config["ADMIN_PASSWORD"]:
            session["is_admin"] = True
            return redirect(url_for("admin"))
        return render_template("admin.html", mode="login", error="Invalid password")

    @app.post("/logout")
    def logout():
        session.pop("is_admin", None)
        return redirect(url_for("admin"))

    @app.get("/edit/<int:post_id>")
    def edit_post(post_id):
        if not session.get("is_admin"):
            return redirect(url_for("admin"))
        
        post = Post.query.get_or_404(post_id)
        return render_template("admin.html", mode="editor", edit_post=post)

    @app.post("/update/<int:post_id>")
    def update_post(post_id):
        if not session.get("is_admin"):
            abort(403)
        
        post = Post.query.get_or_404(post_id)
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        
        if not title or not body:
            return render_template("admin.html", mode="editor", edit_post=post, error="Title and Body are required")
        
        # Update post
        old_slug = post.slug
        post.title = title
        post.body = body
        
        # Update excerpt
        post.excerpt = post.generate_excerpt()
        
        # Update slug if title changed
        new_slug = slugify(title)
        if new_slug != old_slug:
            # Ensure slug uniqueness
            existing = Post.query.filter(Post.slug == new_slug, Post.id != post_id).first()
            if existing:
                new_slug = f"{new_slug}-{post_id}"
            post.slug = new_slug
        
        db.session.commit()
        return redirect(url_for("post_detail", slug=post.slug))

    @app.post("/delete/<int:post_id>")
    def delete_post(post_id):
        if not session.get("is_admin"):
            abort(403)
        
        post = Post.query.get_or_404(post_id)
        db.session.delete(post)
        db.session.commit()
        return redirect(url_for("admin"))

    @app.post("/upload")
    def upload_document():
        if not session.get("is_admin"):
            abort(403)
        
        if 'file' not in request.files:
            return render_template("admin.html", mode="editor", error="No file selected")
        
        file = request.files['file']
        if file.filename == '':
            return render_template("admin.html", mode="editor", error="No file selected")
        
        if not allowed_file(file.filename):
            supported_formats = ', '.join(app.config['ALLOWED_EXTENSIONS'])
            return render_template("admin.html", mode="editor", error=f"Unsupported file format. Supported: {supported_formats}")
        
        try:
            # Read file content
            file_content = file.read()
            
            # Convert document
            title, body, error = converter.convert_document(file_content, file.filename)
            
            if error:
                return render_template("admin.html", mode="editor", error=f"Conversion error: {error}")
            
            if not title or not body:
                return render_template("admin.html", mode="editor", error="Could not extract content from document")
            
            # Create slug
            slug = slugify(title)
            existing = Post.query.filter_by(slug=slug).first()
            if existing:
                slug = f"{slug}-{existing.id + 1}"
            
            # Create post
            post = Post(title=title, slug=slug, body=body)
            db.session.add(post)
            db.session.commit()
            
            flash(f"Document '{file.filename}' successfully uploaded and converted!", "success")
            return redirect(url_for("post_detail", slug=post.slug))
            
        except Exception as e:
            return render_template("admin.html", mode="editor", error=f"Upload error: {str(e)}")

    @app.post("/create")
    def create_post():
        if not session.get("is_admin"):
            abort(403)
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        
        if not title or not body:
            return render_template("admin.html", mode="editor", error="Title and Body are required")
        
        slug = slugify(title)
        # Ensure slug uniqueness
        existing = Post.query.filter_by(slug=slug).first()
        if existing:
            slug = f"{slug}-{existing.id + 1}"
        post = Post(title=title, slug=slug, body=body)
        db.session.add(post)
        db.session.commit()
        return redirect(url_for("post_detail", slug=post.slug))

    @app.get("/search")
    def search():
        query = request.args.get('q', '').strip()
        if not query:
            return redirect(url_for('index'))
        
        # Search in title and body
        posts = Post.query.filter(
            db.or_(
                Post.title.contains(query),
                Post.body.contains(query)
            )
        ).order_by(Post.created_at.desc()).all()
        
        return render_template("search_results.html", posts=posts, query=query)

    @app.get("/api/posts")
    def api_posts():
        posts = Post.query.order_by(Post.created_at.desc()).all()
        return jsonify([p.to_dict() for p in posts])
    
    @app.get("/api/stats")
    def api_stats():
        stats = BlogStats.get_stats()
        stats.update_stats()
        return jsonify({
            "total_posts": stats.total_posts,
            "total_views": stats.total_views,
            "last_updated": stats.last_updated.isoformat()
        })

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5001)