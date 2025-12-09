"""
Database Migration Script
Adds 'notes' and 'tags' columns to Trade table if they don't exist
Run this once after updating the code
"""
import sqlite3
import os

# Path to database
db_path = 'trades.db'

if not os.path.exists(db_path):
    print("Database not found. It will be created on first run.")
    exit(0)

# Connect to database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

migrations_applied = []
migrations_skipped = []

try:
    # Check existing columns
    cursor.execute("PRAGMA table_info(trade)")
    columns = [column[1] for column in cursor.fetchall()]
    
    # Migration 1: Add notes column
    if 'notes' not in columns:
        print("Adding 'notes' column to Trade table...")
        cursor.execute("ALTER TABLE trade ADD COLUMN notes TEXT DEFAULT ''")
        migrations_applied.append('notes')
    else:
        migrations_skipped.append('notes')
    
    # Migration 2: Add tags column
    if 'tags' not in columns:
        print("Adding 'tags' column to Trade table...")
        cursor.execute("ALTER TABLE trade ADD COLUMN tags TEXT DEFAULT ''")
        migrations_applied.append('tags')
    else:
        migrations_skipped.append('tags')
    
    # Commit all changes
    if migrations_applied:
        conn.commit()
        print("\n✓ Successfully applied migrations:")
        for col in migrations_applied:
            print(f"  - {col} column added")
    
    if migrations_skipped:
        print("\n✓ Already migrated (skipped):")
        for col in migrations_skipped:
            print(f"  - {col} column exists")
        
except Exception as e:
    print(f"\n✗ Error during migration: {e}")
    conn.rollback()
finally:
    conn.close()

print("\n" + "="*50)
if migrations_applied:
    print("Migration complete! New features available:")
    if 'notes' in migrations_applied:
        print("  • Trade notes/comments")
    if 'tags' in migrations_applied:
        print("  • Trade tags/categories")
else:
    print("No migrations needed. Database is up to date!")
print("="*50)
print("\nYou can now run the application.")
