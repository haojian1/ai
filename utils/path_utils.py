import os

# 得到项目路径
def get_project_dir():
    # 当前文件绝对路径
    cur_file = os.path.abspath(__file__)
    # 当前文件所在目录
    cur_dir = os.path.dirname(cur_file)
    # 项目所在目录
    project_root = os.path.dirname(cur_dir)

    return project_root

def get_absolute_path(relative_path: str, base_dir: str | None = None) -> str:
    """
    Convert a relative path to an absolute path.
    """

    project_root = get_project_dir()
    return os.path.join(project_root, relative_path)
