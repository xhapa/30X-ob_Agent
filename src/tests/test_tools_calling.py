from ..src.tools.tools import list_files, grep, read_file

def test_tools():
    pattern = "*.md"
    print("-- Test list files --")
    print(f"(pattern): {pattern}")
    listed_files = list_files(pattern=pattern)
    print(listed_files)

if __name__ == "__main__":
    test_tools()