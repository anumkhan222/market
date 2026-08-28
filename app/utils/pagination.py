def build_pagination_meta(total: int, page: int, limit: int) -> dict:
    total_pages = (total + limit - 1) // limit if limit else 0
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
    }


def paginate_list(items: list, page: int, limit: int) -> dict:
    """For results already fully computed in Python (e.g. a ranked search
    result list), slice out the requested page instead of querying Mongo again."""
    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "pagination": build_pagination_meta(len(items), page, limit),
    }
