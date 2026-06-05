from src.tools.tools import list_files, grep, read_file

def test_tools():
    pattern = "*.md"
    print("-- Test list files --")
    print(f"(pattern): {pattern}")
    listed_files = list_files(pattern=pattern)
    print(listed_files)

    sr_pattern = "30X"
    print("\n-- Test grep search --")
    print(f"Search (pattern): {sr_pattern}")
    hints = grep(pattern=sr_pattern)
    print("Hints finded:")
    print(hints)

    sr_path = "01_30X_Organizacion.md"
    print("\n-- Test read files --")
    file_result = read_file(sr_path)
    print(file_result)

if __name__ == "__main__":
    test_tools()