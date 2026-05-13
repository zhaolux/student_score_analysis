from __future__ import annotations

import pandas as pd


def analyze_scores(df):
    df = df.copy()

    subjects = ["语文", "数学", "英语"]

    df["总分"] = df[subjects].sum(axis=1)
    df["平均分"] = df[subjects].mean(axis=1).round(2)
    df["班级排名"] = df.groupby("班级")["总分"].rank(ascending=False, method="min").astype(int)
    df["年级排名"] = df["总分"].rank(ascending=False, method="min").astype(int)

    summary = {
        "学生人数": df["姓名"].nunique(),
        "班级数量": df["班级"].nunique(),
        "语文平均分": round(df["语文"].mean(), 2),
        "数学平均分": round(df["数学"].mean(), 2),
        "英语平均分": round(df["英语"].mean(), 2),
        "年级平均总分": round(df["总分"].mean(), 2),
        "最高总分": df["总分"].max(),
        "最低总分": df["总分"].min(),
    }

    class_summary = (
        df.groupby("班级")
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

    weak_students = df[(df["语文"] < 60) | (df["数学"] < 60) | (df["英语"] < 60)].copy()

    return df, summary, class_summary, weak_students
