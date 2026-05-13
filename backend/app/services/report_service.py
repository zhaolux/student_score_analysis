from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from backend.app.core.types import JsonObject
from backend.app.models.exam import ExamBatch, MultiExamBatch
from backend.app.services.trend_math import class_trend, prepare_multi_exam_data, progress_analysis, student_trend, subject_trend

ReportRecord = JsonObject
ExcelFrames = dict[str, pd.DataFrame]
SingleExamSummary = JsonObject


def _style_workbook(writer: pd.ExcelWriter, sheet_frames: ExcelFrames) -> None:
    workbook = writer.book
    header_format = workbook.add_format({"bold": True, "bg_color": "#D9EAF7", "border": 1})

    for sheet_name, frame in sheet_frames.items():
        worksheet = writer.sheets[sheet_name]
        worksheet.set_column("A:Z", 18)
        for col_num, column_name in enumerate(frame.columns):
            worksheet.write(0, col_num, column_name, header_format)


def _write_excel_sheets(
    writer: pd.ExcelWriter,
    sheet_frames: ExcelFrames,
    *,
    freeze_panes: bool = False,
) -> None:
    for sheet_name, frame in sheet_frames.items():
        frame.to_excel(writer, index=False, sheet_name=sheet_name)
    _style_workbook(writer, sheet_frames)
    if freeze_panes:
        for worksheet in writer.sheets.values():
            worksheet.freeze_panes(1, 0)


def generate_conclusion(summary: SingleExamSummary, class_summary: pd.DataFrame, weak_students: pd.DataFrame) -> str:
    best_class = class_summary.sort_values("平均总分", ascending=False).iloc[0]
    weak_count = len(weak_students)

    conclusion = f"""
本次考试共有 {summary["学生人数"]} 名学生参加，涉及 {summary["班级数量"]} 个班级。

年级平均总分为 {summary["年级平均总分"]} 分，最高总分为 {summary["最高总分"]} 分，最低总分为 {summary["最低总分"]} 分。

从学科表现看：
- 语文平均分为 {summary["语文平均分"]} 分；
- 数学平均分为 {summary["数学平均分"]} 分；
- 英语平均分为 {summary["英语平均分"]} 分。

从班级表现看，{best_class["班级"]} 表现最好，平均总分为 {best_class["平均总分"]} 分。

需要重点关注的学生共有 {weak_count} 人，这些学生至少有一门学科低于 60 分。

教学建议：
1. 对低分学生建立跟踪辅导名单；
2. 对薄弱学科开展专项练习；
3. 对班级平均分差异较大的情况进行教学方法复盘；
4. 对高分学生进行拔高训练。
"""
    return conclusion.strip()


def _build_single_exam_rows(batch: ExamBatch) -> pd.DataFrame:
    rows = [
        {
            "姓名": score.student_name,
            "班级": score.class_name,
            "语文": score.chinese,
            "数学": score.math,
            "英语": score.english,
            "总分": score.total_score,
            "平均分": score.average_score,
            "班级排名": score.class_rank,
            "年级排名": score.grade_rank,
        }
        for score in batch.scores
    ]
    return pd.DataFrame(rows).sort_values("年级排名").reset_index(drop=True)


def _build_single_exam_summary(result_df: pd.DataFrame) -> SingleExamSummary:
    return {
        "学生人数": int(result_df["姓名"].nunique()),
        "班级数量": int(result_df["班级"].nunique()),
        "语文平均分": round(result_df["语文"].mean(), 2),
        "数学平均分": round(result_df["数学"].mean(), 2),
        "英语平均分": round(result_df["英语"].mean(), 2),
        "年级平均总分": round(result_df["总分"].mean(), 2),
        "最高总分": float(result_df["总分"].max()),
        "最低总分": float(result_df["总分"].min()),
    }


def _build_single_exam_class_summary(result_df: pd.DataFrame) -> pd.DataFrame:
    return (
        result_df.groupby("班级")
        .agg(
            学生人数=("姓名", "count"),
            语文平均分=("语文", "mean"),
            数学平均分=("数学", "mean"),
            英语平均分=("英语", "mean"),
            平均总分=("总分", "mean"),
        )
        .round(2)
        .reset_index()
    )


def _build_single_exam_weak_students(result_df: pd.DataFrame) -> pd.DataFrame:
    return result_df[
        (result_df["语文"] < 60) | (result_df["数学"] < 60) | (result_df["英语"] < 60)
    ].copy()


def _build_multi_exam_records(batch: MultiExamBatch) -> list[dict[str, object]]:
    return [
        {
            "考试名称": score.exam_name,
            "考试日期": score.exam_date,
            "姓名": score.student_name,
            "班级": score.class_name,
            "语文": score.chinese,
            "数学": score.math,
            "英语": score.english,
        }
        for score in batch.scores
    ]


def export_excel_report(
    result_df: pd.DataFrame,
    summary: SingleExamSummary,
    class_summary: pd.DataFrame,
    weak_students: pd.DataFrame,
    conclusion: str,
    output_path: str | Path = "reports/学生成绩分析报告.xlsx",
) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    summary_df = pd.DataFrame(list(summary.items()), columns=["指标", "数值"])
    conclusion_df = pd.DataFrame({"分析结论": conclusion.split("\n")})
    sheet_frames: ExcelFrames = {
        "成绩明细": result_df,
        "总体统计": summary_df,
        "班级统计": class_summary,
        "需关注学生": weak_students,
        "文字结论": conclusion_df,
    }

    with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
        _write_excel_sheets(writer, sheet_frames)

    return output_path


def export_growth_excel(
    subject_trend_df: pd.DataFrame,
    class_trend_df: pd.DataFrame,
    student_trend_df: pd.DataFrame,
    improved: pd.DataFrame,
    declined: pd.DataFrame,
    output_path: str | Path = "reports/学生成绩趋势分析报告.xlsx",
) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sheet_frames: ExcelFrames = {
        "科目趋势": subject_trend_df,
        "班级趋势": class_trend_df,
        "学生趋势": student_trend_df,
        "进步学生TOP10": improved,
        "退步学生TOP10": declined,
    }

    with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
        _write_excel_sheets(writer, sheet_frames, freeze_panes=True)

    return output_path


def export_single_exam_report(session: Session, batch_id: str) -> str:
    batch = session.get(ExamBatch, batch_id)
    if batch is None:
        raise ValueError("Batch not found")

    result_df = _build_single_exam_rows(batch)
    summary = _build_single_exam_summary(result_df)
    class_summary = _build_single_exam_class_summary(result_df)
    weak_students = _build_single_exam_weak_students(result_df)
    conclusion = generate_conclusion(summary, class_summary, weak_students)

    output_path = Path("reports") / f"{batch.batch_name}_{batch.id[:8]}_单次考试分析报告.xlsx"
    report_path = export_excel_report(
        result_df=result_df,
        summary=summary,
        class_summary=class_summary,
        weak_students=weak_students,
        conclusion=conclusion,
        output_path=output_path,
    )
    return str(report_path)


def export_multi_exam_trend_report(records: list[ReportRecord], report_name: str) -> str:
    df = pd.DataFrame(records)
    prepared_df = prepare_multi_exam_data(df)
    subject_trend_df = subject_trend(prepared_df)
    class_trend_df = class_trend(prepared_df)
    student_trend_df = student_trend(prepared_df)
    improved_df, declined_df = progress_analysis(prepared_df)

    output_path = Path("reports") / f"{report_name}_趋势分析报告.xlsx"
    report_path = export_growth_excel(
        subject_trend_df=subject_trend_df,
        class_trend_df=class_trend_df,
        student_trend_df=student_trend_df,
        improved=improved_df,
        declined=declined_df,
        output_path=output_path,
    )
    return str(report_path)


def export_multi_exam_batch_report(session: Session, batch_id: str) -> str:
    batch = session.get(MultiExamBatch, batch_id)
    if batch is None:
        raise ValueError("Trend batch not found")

    records = _build_multi_exam_records(batch)
    return export_multi_exam_trend_report(records, f"{batch.batch_name}_{batch.id[:8]}")
