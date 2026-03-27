import re

def parse_query_filter_string(filter_str):
    """
    Parses a Django ORM filter string into a dictionary.
    Example: "name='sumit', age__gte=20" => {'name': 'sumit', 'age__gte': 20}
    """
    pattern = r"(\w+__\w+|\w+)\s*=\s*('[^']*'|\d+|True|False)"
    result = {}
    for match in re.finditer(pattern, filter_str):
        key, value = match.groups()
        value = value.strip()
        # Remove quotes if present
        if value.startswith("'") and value.endswith("'"):
            value = value[1:-1]
        elif value.isdigit():
            value = int(value)
        elif value in ['True', 'False']:
            value = value == 'True'
        result[key] = value
    return result

# Example usage:
# filter_str = "name='sumit', age__gte=20"
# filter_dict = parse_filter_string(filter_str)
# User.objects.filter(**filter_dict)