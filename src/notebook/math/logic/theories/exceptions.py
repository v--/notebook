from notebook.math.logic.exceptions import FormalLogicError


class LogicalTheoryError(FormalLogicError):
    pass


class UnexpectedSymbolError(LogicalTheoryError):
    pass


class UnrecognizedSymbolError(LogicalTheoryError):
    pass
