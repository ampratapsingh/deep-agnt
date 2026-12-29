import datetime
import json


def _coerce_value(val, field_type):
    """Coerce a single value to field_type. Returns (ok, coerced_value)."""
    if isinstance(val, bool):
        return False, None

    type_name = field_type if isinstance(field_type, str) else getattr(field_type, "__name__", "")

    if type_name == "int":
        if isinstance(val, int):
            return True, val
        if isinstance(val, float) and val.is_integer():
            return True, int(val)
        if isinstance(val, str):
            try:
                return True, int(val)
            except ValueError:
                return False, None
        return False, None

    if type_name == "float":
        if isinstance(val, (int, float)):
            return True, float(val)
        if isinstance(val, str):
            try:
                return True, float(val)
            except ValueError:
                return False, None
        return False, None

    if type_name == "date":
        if isinstance(val, str):
            try:
                return True, datetime.date.fromisoformat(val)
            except ValueError:
                return False, None
        return False, None

    if type_name == "str":
        if isinstance(val, str):
            return True, val.strip().lower()
        return False, None

    return False, None


def self_query(question, write, docs, k=3):
    """Parse a model-generated query and filter, validate against SCHEMA/ALLOWED_OPS, and rank docs."""
    reply = write(SELF_QUERY_PROMPT.format(question=question))

    data = None
    if isinstance(reply, str):
        start = reply.find("{")
        end = reply.rfind("}")
        if start != -1 and end != -1 and start < end:
            try:
                parsed = json.loads(reply[start : end + 1])
                if isinstance(parsed, dict):
                    data = parsed
            except json.JSONDecodeError:
                data = None

    if data is None:
        query = question
        clauses = []
    else:
        raw_query = data.get("query")
        query = raw_query.strip() if isinstance(raw_query, str) and raw_query.strip() else question

        clauses = []
        raw_filter = data.get("filter")
        if isinstance(raw_filter, list):
            for clause in raw_filter:
                if not isinstance(clause, dict):
                    continue
                if "field" not in clause or "op" not in clause or "value" not in clause:
                    continue

                field = clause["field"]
                op = clause["op"]
                val = clause["value"]

                if not isinstance(field, str) or not isinstance(op, str):
                    continue
                if field not in SCHEMA:
                    continue

                field_type = SCHEMA[field]
                if op not in ALLOWED_OPS.get(field_type, ()):
                    continue

                if op == "in":
                    if not isinstance(val, list):
                        continue
                    coerced_list = []
                    valid = True
                    for item in val:
                        ok, coerced = _coerce_value(item, field_type)
                        if not ok:
                            valid = False
                            break
                        coerced_list.append(coerced)
                    if not valid:
                        continue
                    clauses.append((field, op, coerced_list))
                else:
                    ok, coerced = _coerce_value(val, field_type)
                    if not ok:
                        continue
                    clauses.append((field, op, coerced))

    matching = [
        doc for doc in docs
        if all(OPS[op](doc[field], value) for field, op, value in clauses)
    ]
    ranked = sorted(matching, key=lambda doc: similarity(query, doc["text"]), reverse=True)

    return {
        "query": query,
        "filter": clauses,
        "ids": [doc["id"] for doc in ranked[:k]],
    }
