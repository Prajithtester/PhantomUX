# Future expansion for Gatling-like DSL
class Scenario:
    def __init__(self, name: str):
        self.name = name
        self.steps = []

    def exec(self, action):
        self.steps.append(action)
        return self
