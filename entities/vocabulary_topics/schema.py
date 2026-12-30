from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class VocabularyTopicBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=1, max_length=100)


class CreateVocabularyTopic(VocabularyTopicBase):
    ...


class UpdateVocabularyTopic(VocabularyTopicBase):
    ...


class VocabularyTopicSchema(VocabularyTopicBase):
    model_config = ConfigDict(from_attributes=True)

    id: int

    words_count: int = 0

    created_at: datetime
    updated_at: datetime