import streamlit as st

# --- Grade mapping ---
grade2gradept = {
    "A": 4.00, "A-": 3.67, "B+": 3.33, "B": 3.00,
    "B-": 2.67, "C+": 2.33, "C": 2.00, "D": 1.00, "F": 0
}

# --- GPA to Grade conversion ---
def get_grade_from_gpa(gpa, mapping=grade2gradept):
    sorted_grades = sorted(mapping.items(), key=lambda x: x[1], reverse=True)
    for grade, value in sorted_grades:
        if gpa >= value:
            return grade
    return "F"

# --- GPA guidance calculator ---
def gpa_guidance(total_credit_hours, completed_credit_hours, current_gpa,
                 num_courses_next_sem, min_required_gpa=3.0, credit_per_course=3):

    current_grade_points = current_gpa * completed_credit_hours
    remaining_credits = total_credit_hours - completed_credit_hours
    next_semester_credits = num_courses_next_sem * credit_per_course + remaining_credits
    required_total_grade_points = min_required_gpa * total_credit_hours
    grade_points_needed = required_total_grade_points - current_grade_points

    if grade_points_needed <= 0:
        return (0, 0)

    min_avg_remainder = grade_points_needed / remaining_credits
    min_avg_next_semester = grade_points_needed / next_semester_credits

    return round(min_avg_next_semester, 2), round(min_avg_remainder, 2)


# --- Streamlit UI ---
st.set_page_config(page_title="GPA Guidance Tool", page_icon="🎓", layout="centered")

st.title("🎓 GPA Guidance Tool")
st.write("Plan your next semester GPA targets to stay above your minimum requirement.")

# --- Input Fields ---
col1, col2 = st.columns(2)
with col1:
    total_credit_hours = st.number_input("Total Credit Hours to Graduate", min_value=1, step=1)
    current_gpa = st.number_input("Current Cumulative GPA", min_value=0.0, max_value=4.0, step=0.01)
with col2:
    completed_credit_hours = st.number_input("Completed Credit Hours", min_value=0, step=1)
    num_courses_next_sem = st.number_input("Courses Next Semester", min_value=1, step=1)

min_required_gpa = st.number_input("Minimum Required GPA (default = 3.0)", min_value=0.0, max_value=4.0, value=3.0, step=0.01)

# --- Button Action ---
if st.button("Calculate GPA Guidance"):
    if completed_credit_hours >= total_credit_hours:
        st.warning("You have already completed your total required credits.")
    else:
        min_next, min_remainder = gpa_guidance(
            total_credit_hours, completed_credit_hours,
            current_gpa, num_courses_next_sem, min_required_gpa
        )

        grade_next = get_grade_from_gpa(min_next)
        grade_remainder = get_grade_from_gpa(min_remainder)

        st.markdown("---")
        st.success(f"📊 **Current GPA:** {current_gpa}")
        st.markdown(
            f"""
            - According to University records, you currently have a cumulative GPA of {current_gpa}. This message is to alert you that we are monitoring your GPA.
            - You must receive a **{grade_next} (≈{min_next})** or higher in the {num_courses_next_sem} courses next semester to meet the 3.0 GPA requirement.
            - You must receive a **{grade_remainder} (≈{min_remainder})** or higher in the remaining courses to meet the 3.0 GPA requirement.
            """    
        )

        if min_next <= 0:
            st.balloons()
            st.info("🎉 You already meet the required GPA! Great job!")

st.markdown("---")

input("\nPress Enter to exit...")