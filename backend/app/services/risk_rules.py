from __future__ import annotations


def get_risk_level(reasons):
    if len(reasons) >= 3:
        return "高风险"
    if len(reasons) == 2:
        return "中风险"
    return "低风险"


def identify_risk_students(df):
    latest_date = df["考试日期"].max()
    latest_df = df[df["考试日期"] == latest_date].copy()

    risk_rows = []

    for _, row in latest_df.iterrows():
        reasons = []

        if row["平均分"] < 60:
            reasons.append("平均分低于60")

        for subject in ["语文", "数学", "英语"]:
            if row[subject] < 60:
                reasons.append(f"{subject}不及格")

        student_all = df[df["姓名"] == row["姓名"]].sort_values("考试日期")
        if len(student_all) >= 2:
            recent_change = student_all.iloc[-1]["总分"] - student_all.iloc[-2]["总分"]
            if recent_change <= -20:
                reasons.append("最近一次总分下降超过20分")

        if reasons:
            risk_rows.append(
                {
                    "姓名": row["姓名"],
                    "班级": row["班级"],
                    "总分": row["总分"],
                    "平均分": row["平均分"],
                    "风险原因": "；".join(reasons),
                    "风险等级": get_risk_level(reasons),
                }
            )

    return risk_rows
