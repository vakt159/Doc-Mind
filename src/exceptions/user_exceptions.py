class UserAlreadyExistException(BaseException):
    pass


class UserNotFoundException(BaseException):
    pass


class WrongLoginOrPasswordException(BaseException):
    pass


class InvalidRefreshTokenPayloadException(BaseException):
    pass


class InvalidTokenType(BaseException):
    pass


class DecodingException(BaseException):
    pass
