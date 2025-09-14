from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
import re

db = SQLAlchemy()

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(220), unique=True, nullable=False)
    body = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_published = db.Column(db.Boolean, default=True)
    view_count = db.Column(db.Integer, default=0)
    
    def __init__(self, **kwargs):
        super(Post, self).__init__(**kwargs)
        if not self.excerpt:
            self.excerpt = self.generate_excerpt()
    
    def generate_excerpt(self):
        # Strip HTML tags and generate excerpt from body
        import re
        # Remove HTML tags
        clean_body = re.sub(r'<[^>]+>', '', self.body)
        # Remove extra whitespace and normalize
        clean_body = re.sub(r'\s+', ' ', clean_body).strip()
        # Split into words and take first 25
        words = clean_body.split()
        excerpt_words = words[:25]  # First 25 words
        excerpt = ' '.join(excerpt_words)
        return excerpt + '...' if len(words) > 25 else excerpt
    
    def get_reading_time(self):
        # Calculate reading time (average 200 words per minute)
        word_count = len(self.body.split())
        reading_time = max(1, round(word_count / 200))
        return reading_time
    
    def increment_views(self):
        self.view_count += 1
        db.session.commit()
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "slug": self.slug,
            "body": self.body,
            "excerpt": self.excerpt,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "is_published": self.is_published,
            "view_count": self.view_count,
            "reading_time": self.get_reading_time()
        }

class BlogStats(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    total_posts = db.Column(db.Integer, default=0)
    total_views = db.Column(db.Integer, default=0)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    @staticmethod
    def get_stats():
        stats = BlogStats.query.first()
        if not stats:
            stats = BlogStats()
            db.session.add(stats)
            db.session.commit()
        return stats
    
    def update_stats(self):
        self.total_posts = Post.query.filter_by(is_published=True).count()
        self.total_views = db.session.query(db.func.sum(Post.view_count)).scalar() or 0
        self.last_updated = datetime.utcnow()
        db.session.commit()