class SomeClassWithoutDependencies:
    pass


class SomeClassWithParameter:
    def __init__(self, value: int) -> None:
        self.value = value


class SomeClassDependingOnAnother:
    def __init__(self, one: SomeClassWithoutDependencies, two: SomeClassWithParameter) -> None:
        self.one = one
        self.two = two


class SomeClassWithStringAnnotation:
    def __init__(self, dependency: "SomeClassWithoutDependencies") -> None:
        self.dependency = dependency


class SomeClassWithDefault:
    def __init__(self, value: int = 5) -> None:
        self.value = value


class A:
    def __init__(self, b: "B") -> None:
        self.b = b


class B:
    def __init__(self, a: A) -> None:
        self.a = a


class ClassWithoutTypeHint:
    def __init__(self, value) -> None:
        self.value = value


class OptionalA:
    def __init__(self, b: "OptionalB" = None) -> None:
        self.b = b


class OptionalB:
    def __init__(self, a: OptionalA) -> None:
        self.a = a
