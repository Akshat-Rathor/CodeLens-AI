from app.ingestion.file_filter import get_source_files

repo_path = "C:/Users/akshat/OneDrive/Desktop/Codebase/backend/app"

files = get_source_files(repo_path)

print("Total files found:", len(files))

for file in files:
    print(file)