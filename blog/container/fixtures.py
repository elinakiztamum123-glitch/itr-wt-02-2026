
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