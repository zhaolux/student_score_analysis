from __future__ import annotations

from io import BytesIO

import pandas as pd
from fastapi import UploadFile

from backend.app.schemas.score import MultiExamScoreItem, ScoreItem

REQUIRED_COLUMNS = ["姓名", "班级", "语文", "数学", "英语"]
MULTI_EXAM_REQUIRED_COLUMNS = ["考试名称", "考试日期", "姓名", "班级", "语文", "数学", "英语"]


def parse_score_excel(upload_file: UploadFile) -> list[ScoreItem]:
    content = upload_file.file.read()
    df = pd.read_excel(BytesIO(content))

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"缺少必要字段：{', '.join(missing_columns)}")

    records = [ScoreItem.model_validate(row) for row in df[REQUIRED_COLUMNS].to_dict(orient="records")]
    if not records:
        raise ValueError("Excel 中没有可分析的数据")

    return records


def parse_multi_exam_excel(upload_file: UploadFile) -> list[MultiExamScoreItem]:
    content = upload_file.file.read()
    df = pd.read_excel(BytesIO(content))

    missing_columns = [column for column in MULTI_EXAM_REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"缺少必要字段：{', '.join(missing_columns)}")

    records = [
        MultiExamScoreItem.model_validate(row)
        for row in df[MULTI_EXAM_REQUIRED_COLUMNS].to_dict(orient="records")
    ]
    if not records:
        raise ValueError("Excel 中没有可分析的数据")

    return records
