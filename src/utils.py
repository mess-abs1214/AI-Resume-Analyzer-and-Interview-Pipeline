import os


def create_folder(path):
    os.makedirs(path, exist_ok=True)


def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)