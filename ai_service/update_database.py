import mysql.connector

print("Connecting to database...")
db = mysql.connector.connect(
    host="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
    port=4000,
    user="2XXhLgJmfeG3miY.root",
    password="e30iivNPS2hnVLSi",
    database="RAG",
    ssl_disabled=False,
    ssl_verify_cert=False,
    ssl_verify_identity=False
)

curr = db.cursor()

print("Checking table structure...")

# Cek apakah kolom source dan metadata sudah ada
try:
    curr.execute("DESCRIBE dokumen")
    columns = [col[0] for col in curr.fetchall()]
    print(f"Current columns: {columns}")
    
    # Tambah kolom source jika belum ada
    if 'source' not in columns:
        print("Adding 'source' column...")
        curr.execute("ALTER TABLE dokumen ADD COLUMN source VARCHAR(255)")
        print("✓ Column 'source' added")
    else:
        print("✓ Column 'source' already exists")
    
    # Tambah kolom metadata jika belum ada
    if 'metadata' not in columns:
        print("Adding 'metadata' column...")
        curr.execute("ALTER TABLE dokumen ADD COLUMN metadata TEXT")
        print("✓ Column 'metadata' added")
    else:
        print("✓ Column 'metadata' already exists")
    
    db.commit()
    print("\n✓ Database structure updated successfully!")
    
except Exception as e:
    print(f"✗ Error: {e}")
    db.rollback()

finally:
    curr.close()
    db.close()
