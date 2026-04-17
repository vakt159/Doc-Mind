class DocumentNotFoundException(BaseException):
    pass


class DocumentAlreadyExist(BaseException):
    pass


class DocumentIsNotProcessedException(BaseException):
    pass


class NoContentToSummarizeException(BaseException):
    pass


class AIException(BaseException):
    pass
