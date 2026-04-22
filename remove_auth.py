"""
Script to remove authentication dependencies from AI training endpoints
"""
import re

# Read the file
with open('backend/app/api/ai_training.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern 1: Remove from function signatures (same line)
pattern1 = r',\s*current_admin:\s*dict\s*=\s*Depends\(get_current_admin\)'
content = re.sub(pattern1, '', content)

# Pattern 2: Remove standalone parameter line
pattern2 = r'\n\s*current_admin:\s*dict\s*=\s*Depends\(get_current_admin\)[,\)]'
content = re.sub(pattern2, '\n)', content)

# Pattern 3: Remove reference to current_admin in function bodies (uploaded_by and started_by)
pattern3 = r'uploaded_by=current_admin\["username"\]'
content = re.sub(pattern3, 'uploaded_by="admin"', content)

pattern4 = r'started_by=current_admin\["username"\]'
content = re.sub(pattern4, 'started_by="admin"', content)

# Write back
with open('backend/app/api/ai_training.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Successfully removed authentication from all AI training endpoints")
print("✅ Replaced current_admin references with 'admin'")
