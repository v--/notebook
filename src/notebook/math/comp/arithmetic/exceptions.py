from notebook.math.comp.exceptions import ComputabilityError


class RecursiveFunctionError(ComputabilityError):
    pass


class RecursiveFunctionVariableError(RecursiveFunctionError, ValueError):
    pass


class ArithmeticEncodingError(RecursiveFunctionError):
    pass


class ArithmeticEncodingKeyError(ArithmeticEncodingError, KeyError):
    pass
