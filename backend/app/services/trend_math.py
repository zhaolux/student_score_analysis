from __future__ import annotations

import pandas as pd


SUBJECTS = ["语文", "数学", "英语"]


def prepare_multi_exam_data(df):
    required_columns = ["考试名称", "考试日期", "姓名", "班级"] + SUBJECTS

    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"缺少必要字段：{col}")

    df = df.copy()
    df["考试日期"] = pd.to_datetime(df["考试日期"])
    df["总分"] = df[SUBJECTS].sum(axis=1)
    df["平均分"] = df[SUBJECTS].mean(axis=1).round(2)

    return df


def subject_trend(df):
    return (
        df.groupby(["考试日期", "考试名称"])[SUBJECTS]
        .mean()
        .round(2)
        .reset_index()
        .sort_values("考试日期")
    )


def class_trend(df):
    return (
        df.groupby(["考试日期", "考试名称", "班级"])
        .agg(平均总分=("总分", "mean"))
        .round(2)
        .reset_index()
        .sort_values(["考试日期", "班级"])
    )


def student_trend(df):
    return (
        df[["考试日期", "考试名称", "姓名", "班级", "总分", "平均分"]]
        .sort_values(["姓名", "考试日期"])
        .reset_index(drop=True)
    )


def progress_analysis(df):
    df = df.sort_values("考试日期")

    first_exam = df["考试日期"].min()
    last_exam = df["考试日期"].max()

    first_df = df[df["考试日期"] == first_exam][["姓名", "班级", "总分"]]
    last_df = df[df["考试日期"] == last_exam][["姓名", "班级", "总分"]]

    merged = first_df.merge(last_df, on=["姓名", "班级"], suffixes=("_首次", "_末次"))
    merged["总分变化"] = merged["总分_末次"] - merged["总分_首次"]

    improved = merged.sort_values("总分变化", ascending=False).head(10)
    declined = merged.sort_values("总分变化", ascending=True).head(10)

    return improved, declined
