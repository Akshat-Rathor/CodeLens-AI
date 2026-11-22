
def chunk_code(
    file_path: str,
    parsed_data: dict,
    max_lines: int = 80,
    overlap: int = 10
) -> list[dict]:

    with open(file_path, "r", encoding="utf-8", errors="replace") as file:
        source_lines = file.readlines()

    chunks = []

    # Collect functions and classes
    symbols = []

    for function in parsed_data["functions"]:
        symbols.append({
            "name": function["name"],
            "type": "function",
            "start_line": function["start_line"],
            "end_line": function["end_line"]
        })

    for cls in parsed_data["classes"]:
        symbols.append({
            "name": cls["name"],
            "type": "class",
            "start_line": cls["start_line"],
            "end_line": cls["end_line"]
        })

    # Sort symbols by their starting line
    symbols.sort(key=lambda x: x["start_line"])

    # If no functions or classes exist, chunk the entire file
    if not symbols:
        symbols.append({
            "name": file_path,
            "type": "module",
            "start_line": 1,
            "end_line": len(source_lines)
        })

    # Generate chunks
    for symbol in symbols:

        start = symbol["start_line"]
        end = symbol["end_line"]

        symbol_lines = source_lines[start - 1:end]

        offset = 0

        while offset < len(symbol_lines):

            chunk_lines = symbol_lines[offset:offset + max_lines]

            chunk_start = start + offset
            chunk_end = chunk_start + len(chunk_lines) - 1

            chunks.append({
                "chunk_id": f"{file_path}:{symbol['name']}:{chunk_start}",
                "file_path": file_path,
                "symbol_name": symbol["name"],
                "symbol_type": symbol["type"],
                "start_line": chunk_start,
                "end_line": chunk_end,
                "content": "".join(chunk_lines),
                "imports": parsed_data.get("imports", [])
            })

            if offset + max_lines >= len(symbol_lines):
                break

            offset += max_lines - overlap

    return chunks
