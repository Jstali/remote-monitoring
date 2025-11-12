import random
import string


class PasswordGenerator:
    """Simple password generator replacement used by app.views."""

    def __init__(self, length: int = 12, charset: str | None = None) -> None:
        self.length = length
        self.charset = charset or (string.ascii_letters + string.digits)

    def generate(self) -> str:
        return ''.join(random.choices(self.charset, k=self.length))
