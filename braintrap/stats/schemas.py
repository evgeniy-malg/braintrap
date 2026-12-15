__all__ = ('PlayerStats', 'TrapStat', 'players_adapter')

from pydantic import BaseModel, computed_field, ConfigDict, Field, TypeAdapter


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


players_adapter = TypeAdapter(list[PlayerStats])


def __dir__():
    return __all__
