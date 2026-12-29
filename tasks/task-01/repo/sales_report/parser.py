def parse_row(line: str) -> list[str]:
    stripped = line.rstrip("\r\n")
    if not stripped:
        return []
    return [field.strip() for field in stripped.split(",")]
