def error(code, message, part_id=""):
    return {"level": "error", "code": code, "part_id": part_id, "message": message}


def warning(code, message, part_id=""):
    return {"level": "warning", "code": code, "part_id": part_id, "message": message}
