__all__ = (
    'Guess',
    'PlayerStats',
    'Question',
    'TrapStat',
    'players_adapter',
)

from pydantic import BaseModel, computed_field, ConfigDict, Field, TypeAdapter

from stats.models import StatGuess


def __dir__():
    return __all__


class TrapStat(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')

    name: str = Field(min_length=1)
    shown: int = Field(ge=0)
    pull: int = Field(ge=0, le=100)

    @computed_field
    @property
    def resistance(self) -> int:
        return 100 - self.pull if self.shown else 0


class PlayerStats(BaseModel):
    user_id: int = Field(validation_alias='id')
    username: str
    solved_count: int = Field(ge=0)
    total_verdicts: int = Field(gt=0)
    avg_confidence: float | None = Field(ge=0, le=100)

    @property
    def accuracy(self) -> float:
        return self.solved_count / self.total_verdicts


class Guess(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    guess: int = Field(strict=True, ge=0, le=100)
    actual: int = Field(strict=True, ge=0, le=100)

    @property
    def error(self) -> int:
        return abs(self.guess - self.actual)


class Question(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        validate_assignment=True,
        extra='forbid',
    )

    target_id: int = Field(validation_alias='pk')
    kind: str = StatGuess.Kind.LIFE
    title: str
    prompt: str
    hint: str
    actual_percent: int = Field(strict=True, ge=0, le=100)
    source: str
    user_guess: Guess | None = None
    badge: str = 'Статистика из жизни'

    @property
    def actual(self) -> int:
        if self.user_guess is not None:
            return self.user_guess.actual

        return self.actual_percent

    @property
    def key(self) -> str:
        return f'{self.kind}:{self.target_id}'

    @property
    def short_title(self) -> str:
        return self.title or self.prompt


players_adapter = TypeAdapter(list[PlayerStats])
