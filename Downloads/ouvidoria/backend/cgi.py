from email.message import Message


def parse_header(line):
    """
    Compatibility replacement for the removed stdlib cgi.parse_header.

    This provides the behavior needed by packages such as zeep when parsing
    HTTP Content-Type headers.
    """
    if not line:
        return "", {}

    message = Message()
    message["content-type"] = line

    main_value = message.get_content_type()
    params = {
        key: value
        for key, value in message.get_params()[1:]
    }

    return main_value, params