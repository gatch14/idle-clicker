def format_number(n: int) -> str:
    """Return human-readable abbreviated number. Below 1000: raw int."""
    if n < 1_000:
        return str(n)
    for threshold, suffix in [
        (1_000_000_000_000, 'T'),
        (1_000_000_000,     'B'),
        (1_000_000,         'M'),
        (1_000,             'K'),
    ]:
        if n >= threshold:
            return f'{n / threshold:.1f}{suffix}'
    return str(n)  # unreachable; satisfies type checker
