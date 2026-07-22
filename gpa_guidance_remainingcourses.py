import math
from decimal import Decimal, ROUND_CEILING
import streamlit as st
import pandas as pd

# ------------------ Core logic ------------------
GRADE2PT = {"A": 4.00, "A-": 3.67, "B+": 3.33, "B": 3.00, "B-": 2.67, "C+": 2.33, "C": 2.00}

def get_grade_from_gpa(gpa: float, mapping=GRADE2PT) -> str:
    """Floor GPA to nearest letter grade cutoff."""
    for grade, value in sorted(mapping.items(), key=lambda x: x[1], reverse=True):
        if gpa >= value:
            return grade
    return "F"

def calc_min_gpa(total_credits, completed_credits, curr_gpa, min_gpa):
    remaining_credits = total_credits - completed_credits
    points_needed = min_gpa * total_credits - curr_gpa * completed_credits
    required_avg = Decimal(points_needed) / Decimal(remaining_credits)
    required_avg_ceiled = required_avg.quantize(Decimal("0.01"), rounding=ROUND_CEILING)
    return float(required_avg_ceiled)

def forbidden_grades(completed_credits, total_credits, curr_gpa, target_gpa=3.0, per_course_credits=3.0):
    grade2points = GRADE2PT
    R = total_credits - completed_credits
    if R <= 0:
        return set(), {g: 0 for g in grade2points}

    N = R / per_course_credits
    needed_total_points = target_gpa * total_credits
    current_points = curr_gpa * completed_credits
    required_remaining_points = needed_total_points - current_points

    if required_remaining_points <= 0:
        return set(), {g: int(N) for g in grade2points}

    if required_remaining_points > 4.0 * R:
        return set(grade2points.keys()), {g: 0 for g in grade2points}

    forbidden_once, max_count = set(), {}
    for g, p in grade2points.items():
        pts_one = p * per_course_credits + 4.0 * (R - per_course_credits)
        if pts_one < required_remaining_points:
            forbidden_once.add(g)
        kmax_float = (N * 4.0 - (required_remaining_points / per_course_credits)) / (4.0 - p)
        kmax = int(max(0, min(N, math.floor(kmax_float + 1e-9))))
        max_count[g] = kmax
    return forbidden_once, max_count

# ------------------ Streamlit UI ------------------
st.set_page_config(page_title="GPA Planner", page_icon="🎓", layout="centered")
st.title("🎓 GPA Planner — Remaining Courses")

with st.sidebar:
    st.header("Inputs")
    total_credit_hours = st.number_input("Total credit hours", min_value=1, value=33)
    completed_credit_hours = st.number_input("Completed credit hours", min_value=0, value=27)
    current_gpa = st.number_input("Current GPA", min_value=0.0, max_value=4.0, step=0.01, value=2.95)
    num_courses_next_sem = st.number_input("Courses next semester", min_value=0, value=2)
    min_required_gpa = st.number_input("Minimum required GPA", min_value=0.0, max_value=4.0, step=0.01, value=3.0)
    per_course_credit = st.number_input("Credits per course", min_value=0.1, value=3.0)
    run = st.button("Calculate")

st.markdown("---")

if run:
    if completed_credit_hours >= total_credit_hours:
        st.error("Completed credits must be less than total credits.")
    else:
        min_gpa = calc_min_gpa(total_credit_hours, completed_credit_hours, current_gpa, min_required_gpa)
        if min_gpa > 4.0:
            st.error("Not possible to graduate, even with all A's.")
        else:
            st.success(
                f"According to University records, you currently have a GPA of **{current_gpa:.2f}**.\n\n"
                f"You must receive **{get_grade_from_gpa(min_gpa)} (equivalent to {min_gpa:.2f})** "
                f"in the remaining courses to meet the {min_required_gpa:.1f} GPA requirement."
            )

            forbidden, max_allow = forbidden_grades(completed_credit_hours, total_credit_hours, current_gpa, min_required_gpa, per_course_credit)

            st.subheader("📉 Graduation Risk Analysis")
            if not forbidden:
                st.info("✅ You can still graduate — no single grade type is outright forbidden.")
            else:
                st.warning(f"⚠️ You cannot afford to get any of these grades even once: {', '.join(sorted(forbidden))}")

            df = pd.DataFrame({
                "Grade": sorted(GRADE2PT.keys(), key=lambda g: GRADE2PT[g], reverse=True),
                "Max Courses Allowed (others are A's)": [max_allow[g] for g in sorted(GRADE2PT.keys(), key=lambda g: GRADE2PT[g], reverse=True)]
            })
            st.table(df)

            nonforbidden = [g for g in GRADE2PT if g not in forbidden]
            if nonforbidden:
                lowest_allowed = sorted(nonforbidden, key=lambda x: GRADE2PT[x])[0]
                st.info(f"You cannot afford to get less than **{lowest_allowed}** in the remaining courses to meet the {min_required_gpa:.1f} GPA requirement.")
            else:
                st.error("You need to take additional courses to be able to graduate.")

else:
    st.info("Enter your details in the sidebar and click **Calculate** to begin.")

st.caption("Built with Streamlit. Modify the grade scale in code if your university differs.")


