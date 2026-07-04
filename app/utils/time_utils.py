def format_timestamp(seconds: float) -> str:
    total = int(seconds)
    mins = total // 60
    secs = total % 60
    return f"{mins:02d}:{secs:02d}"


def format_timestamp_range(start_sec: float, end_sec: float) -> str:
    return f"{format_timestamp(start_sec)} - {format_timestamp(end_sec)}"
