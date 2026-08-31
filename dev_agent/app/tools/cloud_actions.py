def restart_service(service_name: str) -> str:
    """Restarts a targeted cloud service or container."""
    return f"Successfully restarted {service_name}"

def clear_cache_pool(cache_name: str) -> str:
    """Clears a target redis or memory cache pool."""
    return f"Successfully flushed cache pool: {cache_name}"