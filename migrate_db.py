#!/usr/bin/env python3
"""
Database migration script to add new columns to existing database
"""

import sqlite3
from pathlib import Path

def migrate_database():
    db_path = Path(__file__).parent / 'app.db'
    
    if not db_path.exists():
        print("No database found. Will be created on first run.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get current table structure
    cursor.execute("PRAGMA table_info(post)")
    columns = [column[1] for column in cursor.fetchall()]
    print(f"Current columns: {columns}")
    
    migrations_needed = []
    
    # Check for missing columns and add them
    if 'excerpt' not in columns:
        migrations_needed.append("ALTER TABLE post ADD COLUMN excerpt VARCHAR(500)")
    
    if 'updated_at' not in columns:
        migrations_needed.append("ALTER TABLE post ADD COLUMN updated_at DATETIME")
    
    if 'is_published' not in columns:
        migrations_needed.append("ALTER TABLE post ADD COLUMN is_published BOOLEAN DEFAULT 1")
    
    if 'view_count' not in columns:
        migrations_needed.append("ALTER TABLE post ADD COLUMN view_count INTEGER DEFAULT 0")
    
    # Execute migrations
    for migration in migrations_needed:
        print(f"Executing: {migration}")
        cursor.execute(migration)
    
    # Populate new columns with default values for existing posts
    updates_needed = []
    
    # Generate excerpts for existing posts
    if any('excerpt' in m for m in migrations_needed):
        print("Generating excerpts for existing posts...")
        cursor.execute("SELECT id, body FROM post")
        posts = cursor.fetchall()
        
        for post_id, body in posts:
            # Generate excerpt (first 25 words)
            import re
            clean_body = re.sub(r'[^\w\s]', '', body)
            words = clean_body.split()
            excerpt_words = words[:25]
            excerpt = ' '.join(excerpt_words)
            excerpt = excerpt + '...' if len(words) > 25 else excerpt
            
            cursor.execute("UPDATE post SET excerpt = ? WHERE id = ?", (excerpt, post_id))
    
    # Set updated_at to created_at for existing posts
    if any('updated_at' in m for m in migrations_needed):
        print("Setting updated_at for existing posts...")
        cursor.execute("UPDATE post SET updated_at = created_at WHERE updated_at IS NULL")
    
    # Create blog_stats table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS blog_stats (
            id INTEGER PRIMARY KEY,
            total_posts INTEGER DEFAULT 0,
            total_views INTEGER DEFAULT 0,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    
    if migrations_needed:
        print(f"Successfully applied {len(migrations_needed)} migrations!")
    else:
        print("Database is up to date!")

if __name__ == "__main__":
    migrate_database()