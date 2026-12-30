from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from core.models.vocabluary import VocabularyWordStatus, VocabularyEnrichmentStatus


class VocabularyWordBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    word: str = Field(min_length=1, max_length=255)
    translation: str = Field(min_length=1, max_length=255)

    topic_id: int | None = Field(default=None, gt=0)


class CreateVocabularyWord(VocabularyWordBase):
    ...


class UpdateVocabularyWord(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    word: str | None = Field(default=None, min_length=1, max_length=255)
    translation: str | None = Field(default=None, min_length=1, max_length=255)

    topic_id: int | None = Field(default=None, gt=0)

    notes: str | None = None
    status: VocabularyWordStatus | None = None

    is_favorite: bool | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        not_nullable_fields = {
            "word",
            "translation",
            "status",
            "is_favorite",
            "is_active"
        }

        for field in self.model_fields_set & not_nullable_fields:
            if getattr(self, field) is None:
                raise ValueError(f"Field '{field}' cannot be null")

        return self


class VocabularyEnrichmentSchema(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    transcription: str = Field(min_length=1, max_length=255)
    part_of_speech: str = Field(min_length=1, max_length=100)

    definition: str = Field(min_length=1, max_length=1_000)

    example: str = Field(min_length=1, max_length=1_000)
    example_translation: str = Field(min_length=1, max_length=1_000)


class VocabularyWordSchema(VocabularyWordBase):
    model_config = ConfigDict(from_attributes=True)

    id: int

    transcription: str | None
    part_of_speech: str | None
    definition: str | None

    example: str | None
    example_translation: str | None

    notes: str | None

    status: VocabularyWordStatus
    enrichment_status: VocabularyEnrichmentStatus

    is_active: bool
    is_favorite: bool

    next_review_at: datetime | None
    last_review_at: datetime | None

    interval_days: int
    correct_count: int
    wrong_count: int

    created_at: datetime
    updated_at: datetime