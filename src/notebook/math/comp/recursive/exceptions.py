from notebook.math.comp.exceptions import ComputabilityError


class RecursiveFunctionError(ComputabilityError):
    pass


class RecursiveFunctionArityError(RecursiveFunctionError, ValueError):
    pass


class RecursiveFunctionVariableError(RecursiveFunctionError, ValueError):
    pass
