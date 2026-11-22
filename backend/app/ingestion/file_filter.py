import os


IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    "__pycache__",
    "venv",
    ".venv",
    "dist",
    "build"
}


SUPPORTED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".cpp",
    ".c",
    ".h",
    ".hpp",
    ".go",
    ".rs",
    ".md",
    ".json",
    ".yaml",
    ".yml"
}

def get_source_files(repo_path: str) -> list[str]:

    source_files = []

    for root, directories, files in os.walk(repo_path):

        directories[:] = [
            directory
            for directory in directories
            if directory not in IGNORED_DIRECTORIES
        ]

        for file in files:

            extension = os.path.splitext(file)[1].lower()

            if extension in SUPPORTED_EXTENSIONS:

                full_path = os.path.join(root, file)

                source_files.append(full_path)

    return source_files