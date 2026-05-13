from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from backend.app.core.types import JsonObject


class ScoreItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(alias="姓名", min_length=1)
    class_name: str = Field(alias="班级", min_length=1)
    chinese: float = Field(alias="语文", ge=0, le=150)
    math: float = Field(alias="数学", ge=0, le=150)
    english: float = Field(alias="英语", ge=0, le=150)

    def to_analysis_dict(self) -> JsonObject:
        return {
            "姓名": self.name,
            "班级": self.class_name,
            "语文": self.chinese,
            "数学": self.math,
            "英语": self.english,
        }


class MultiExamScoreItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    exam_name: str = Field(alias="考试名称", min_length=1)
    exam_date: str = Field(alias="考试日期", min_length=1)
    name: str = Field(alias="姓名", min_length=1)
    class_name: str = Field(alias="班级", min_length=1)
    chinese: float = Field(alias="语文", ge=0, le=150)
    math: float = Field(alias="数学", ge=0, le=150)
    english: float = Field(alias="英语", ge=0, le=150)

    def to_analysis_dict(self) -> JsonObject:
        return {
            "考试名称": self.exam_name,
            "考试日期": self.exam_date,
            "姓名": self.name,
            "班级": self.class_name,
            "语文": self.chinese,
            "数学": self.math,
            "英语": self.english,
        }
