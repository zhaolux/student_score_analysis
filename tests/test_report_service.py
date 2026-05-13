from __future__ import annotations

import pandas as pd
import pytest

pytest.importorskip("sqlalchemy")

from backend.app.services.report_service import export_excel_report, export_growth_excel, generate_conclusion


def test_generate_conclusion_prefers_best_class() -> None:
    summary = {
        "学生人数": 2,
        "班级数量": 2,
        "语文平均分": 90,
        "数学平均分": 91,
        "英语平均分": 92,
        "年级平均总分": 273,
        "最高总分": 300,
        "最低总分": 240,
    }
    class_summary = pd.DataFrame(
        [
            {"班级": "高一(1)班", "平均总分": 280},
            {"班级": "高一(2)班", "平均总分": 260},
        ]
    )
    weak_students = pd.DataFrame([{"姓名": "张三"}])

    conclusion = generate_conclusion(summary, class_summary, weak_students)

    assert "高一(1)班" in conclusion
    assert "重点关注的学生共有 1 人" in conclusion


def test_export_excel_report_creates_file(tmp_path) -> None:
    result_df = pd.DataFrame(
        [
            {"姓名": "张三", "班级": "高一(1)班", "语文": 90, "数学": 91, "英语": 92, "总分": 273, "平均分": 91, "班级排名": 1, "年级排名": 1},
        ]
    )
    summary = {
        "学生人数": 1,
        "班级数量": 1,
        "语文平均分": 90,
        "数学平均分": 91,
        "英语平均分": 92,
        "年级平均总分": 273,
        "最高总分": 273,
        "最低总分": 273,
    }
    class_summary = pd.DataFrame(
        [{"班级": "高一(1)班", "学生人数": 1, "语文平均分": 90, "数学平均分": 91, "英语平均分": 92, "平均总分": 273}]
    )
    weak_students = pd.DataFrame(columns=result_df.columns)
    conclusion = "demo conclusion"

    output = export_excel_report(
        result_df=result_df,
        summary=summary,
        class_summary=class_summary,
        weak_students=weak_students,
        conclusion=conclusion,
        output_path=tmp_path / "report.xlsx",
    )

    assert output.exists()
    assert output.stat().st_size > 0


def test_export_growth_excel_creates_file(tmp_path) -> None:
    subject_trend_df = pd.DataFrame([{"考试名称": "一模", "总分": 280}])
    class_trend_df = pd.DataFrame([{"班级": "高一(1)班", "总分": 280}])
    student_trend_df = pd.DataFrame([{"姓名": "张三", "总分": 280}])
    improved = pd.DataFrame([{"姓名": "张三"}])
    declined = pd.DataFrame([{"姓名": "李四"}])

    output = export_growth_excel(
        subject_trend_df=subject_trend_df,
        class_trend_df=class_trend_df,
        student_trend_df=student_trend_df,
        improved=improved,
        declined=declined,
        output_path=tmp_path / "growth.xlsx",
    )

    assert output.exists()
    assert output.stat().st_size > 0
