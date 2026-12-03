def exception_to_last_result(exception: Exception):
    return error_message_to_last_result(str(exception))

def error_message_to_last_result(message: str, content: str = None, omit_page: bool = False):
    result = {"status": "failed", "content": content, "error": message, 'omit_page': omit_page}
    return result

def content_to_last_result(content: str):
    return {"status": "success", "content": content, "error": None, "omit_page": False}