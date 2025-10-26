from bson import ObjectId


def to_object_id(id_str: str) -> ObjectId:
    return ObjectId(id_str)


def normalize_ids(doc: dict, extra_id_fields=None) -> dict:
    if not doc:
        return doc
    d = dict(doc)
    if d.get("_id") is not None:
        d["_id"] = str(d["_id"])
    for key in (extra_id_fields or []):
        if d.get(key) is not None and isinstance(d[key], ObjectId):
            d[key] = str(d[key])
    return d

