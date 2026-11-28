class CatalogError(Exception):
    pass


class InvalidBookError(CatalogError):
    pass


class DuplicateIdError(CatalogError):
    pass


class BookNotFoundError(CatalogError):
    pass


class UnsupportedBookFormatError(CatalogError):
    pass


class BrokenFailError(CatalogError):
    pass
