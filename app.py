import streamlit as st
from decimal import Decimal, ROUND_CEILING
import math

# Grade mapping
grade2gradept = {
    "A": 4.00, "A-": 3.67, "B+": 3.33, "B": 3.00, 
    "B-": 2.67, "C+": 2.33, "C": 2.00
}

def get_grade_from_gpa(gpa, mapping=grade2gradept):
    """Convert a GPA value to the nearest matching letter grade (flooring logic)."""
    sorted_grades = sorted(mapping.items(), key=lambda x: x[1], reverse=True)
    for grade, value in sorted_grades:
        if gpa >= value:
            return grade
    return "F"

def calc_min_gpa(total_credits, completed_credits, curr_gpa, min_gpa):
    """Compute the minimum average GPA needed across remaining credits."""
    remaining_credits = total_credits - completed_credits
    points_needed = min_gpa * total_credits - curr_gpa * completed_credits
    required_avg = ((Decimal(str(points_needed))) / Decimal(str(remaining_credits)))
    required_avg_ceiled = required_avg.quantize(Decimal("0.01"), rounding=ROUND_CEILING)
    return float(required_avg_ceiled)

def calc_min_gpa_next_sem(total_credits, completed_credits, curr_gpa, min_gpa, next_sem_credits):
    """Compute the minimum average GPA needed across next semester's credits only."""
    points_now = curr_gpa * completed_credits
    points_required = min_gpa * (completed_credits + next_sem_credits)
    points_needed_next_sem = points_required - points_now
    required_avg = Decimal(str(points_needed_next_sem)) / Decimal(str(next_sem_credits))
    return float(required_avg)

def forbidden_grades(completed_credits, total_credits, curr_gpa, target_gpa=3.0, per_course_credits=3.0, grade2points=None):
    """
    Returns:
      - forbidden_once: grades you cannot get even once and still graduate.
      - max_count_per_grade: max # of courses you can afford at each grade (rest A's).
    """
    if grade2points is None:
        grade2points = grade2gradept

    R = total_credits - completed_credits
    if R <= 0:
        return set(), {g: 0 for g in grade2points}

    N = R / per_course_credits
    needed_total_points = target_gpa * total_credits
    current_points = curr_gpa * completed_credits
    required_remaining_points = needed_total_points - current_points

    if required_remaining_points <= 0:
        return set(), {g: int(N) for g in grade2points}

    if required_remaining_points > 4.0 * R + 1e-9:
        return set(grade2points.keys()), {g: 0 for g in grade2points}

    forbidden_once = set()
    max_count_per_grade = {}

    for g, p in grade2points.items():
        points_if_one_g = p * per_course_credits + 4.0 * (R - per_course_credits)
        if points_if_one_g + 1e-9 < required_remaining_points:
            forbidden_once.add(g)

        if abs(4.0 - p) < 1e-12:
            kmax = int(N) if 4.0 * R + 1e-9 >= required_remaining_points else -1
        else:
            kmax_float = (N * 4.0 - (required_remaining_points / per_course_credits)) / (4.0 - p)
            kmax = int(max(0, min(N, math.floor(kmax_float + 1e-9))))
        max_count_per_grade[g] = kmax

    return forbidden_once, max_count_per_grade

# Streamlit App
st.set_page_config(page_title="GPA Calculator", page_icon="🎓", layout="centered")

st.title("🎓 GPA Calculator & Graduation Analysis")
st.markdown("Calculate your required GPA to meet graduation requirements")

# Input Section
st.header("Enter Your Information")

col1, col2 = st.columns(2)

with col1:
    total_credit_hours = st.number_input("Total Credit Hours Required", min_value=1, value=120, step=1)
    completed_credit_hours = st.number_input("Credit Hours Completed", min_value=0, value=90, step=1)
    current_gpa = st.number_input("Current GPA", min_value=0.0, max_value=4.0, value=3.2, step=0.01, format="%.2f")

with col2:
    num_courses_next_sem = st.number_input("Courses Next Semester", min_value=1, value=5, step=1)
    per_course_credit = st.number_input("Credits Per Course", min_value=1.0, value=3.0, step=0.5)
    min_required_gpa = st.number_input("Minimum Required GPA", min_value=0.0, max_value=4.0, value=3.0, step=0.1, format="%.1f")

if st.button("Calculate", type="primary"):
    next_sem_credits = num_courses_next_sem * per_course_credit
    
    # Validation
    if completed_credit_hours >= total_credit_hours:
        st.error("❌ Completed credits cannot exceed or equal total credits!")
    elif current_gpa < 0 or current_gpa > 4:
        st.error("❌ Invalid GPA input!")
    else:
        min_gpa_next = calc_min_gpa_next_sem(total_credit_hours, completed_credit_hours, 
                                              current_gpa, min_required_gpa, next_sem_credits)
        min_gpa = calc_min_gpa(total_credit_hours, completed_credit_hours, 
                               current_gpa, min_required_gpa)
        
        # Results Section
        st.header("📊 Results")
        
        if min_gpa > 4:
            st.error("""
            **⚠️ Graduation Not Currently Possible**
            
            After reviewing your academic progress, it appears that you are currently not eligible to graduate.
            To meet the program requirements, please enroll in additional courses as advised by your 
            department or academic advisor.
            """)
        else:
            # Next Semester Requirements
            if min_gpa_next < 4:
                st.info(f"""
                **📢 Next Semester Alert**
                
                According to University records, you currently have a cumulative GPA of **{current_gpa:.2f}**. 
                This message is to alert you that we are monitoring your GPA.
                
                You must receive an average of **{get_grade_from_gpa(min_gpa_next)}** in the next semester 
                courses to meet the {min_required_gpa:.1f} GPA requirement.
                """)
            
            # Overall Requirements
            st.success(f"""
            **📋 Overall Requirement**
            
            According to University records, you currently have a cumulative GPA of **{current_gpa:.2f}**.
            
            You must receive an average of **{get_grade_from_gpa(min_gpa)}** in the remaining courses 
            to meet the {min_required_gpa:.1f} GPA requirement.
            """)
            
            # Graduation Risk Analysis
            st.header("⚠️ Graduation Risk Analysis")
            
            forbidden, max_allow = forbidden_grades(
                completed_credit_hours, total_credit_hours,
                current_gpa, min_required_gpa, per_course_credit, grade2gradept
            )
            
            if not forbidden:
                st.success("✅ You can still graduate — no single grade type is outright forbidden.")
            else:
                st.warning(f"⚠️ You cannot afford to get any of these grades even once: **{', '.join(forbidden)}**")
            
            # Maximum allowed grades table
            st.subheader("Maximum Courses Allowed per Grade")
            st.markdown("*Assuming all other courses are A's*")
            
            grade_data = []
            for g, c in sorted(max_allow.items(), key=lambda x: grade2gradept[x[0]], reverse=True):
                grade_data.append({"Grade": g, "Max Courses Allowed": c})
            
            st.table(grade_data)
            
            # Minimum acceptable grade
            nonforbidden = [g for g in grade2gradept if g not in forbidden]
            
            if nonforbidden:
                lowest_allowed = sorted(nonforbidden, key=lambda x: grade2gradept[x])[0]
                st.warning(f"""
                **📌 Important Note**
                
                You cannot afford to get less than **{lowest_allowed}** in each of the remaining courses 
                to meet the {min_required_gpa:.1f} GPA requirement.
                """)
            else:
                st.error("⚠️ You need to take more courses to be able to graduate")

# Footer
st.markdown("---")
st.markdown("*This calculator helps students plan their academic path to graduation.*")