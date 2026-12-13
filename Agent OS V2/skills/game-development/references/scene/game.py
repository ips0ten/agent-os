from dataclasses import dataclass


TRACK = "..~.B"


@dataclass(frozen=True)
class Round:
    position: int = 0
    jumps: int = 1

    @property
    def outcome(self):
        return {"~": "lost", "B": "won"}.get(TRACK[self.position], "playing")

    def move(self, action):
        if self.outcome != "playing" or action not in ("w", "j"):
            return self
        if action == "j" and not self.jumps:
            return self
        distance = 2 if action == "j" else 1
        return Round(min(self.position + distance, len(TRACK) - 1), self.jumps - (action == "j"))

    def board(self):
        return TRACK[:self.position] + "@" + TRACK[self.position + 1:]
