import tempfile
from git import Repo

def clone_repository(repo_url, branch='main'):
    # clone a github repo into a temp dictionary and return path of that cloned repo

    temp_dir = tempfile.mkdtemp(prefix = 'codelens')
    Repo.clone_from(repo_url,temp_dir)
    return temp_dir
