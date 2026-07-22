from decimal import Decimal, ROUND_CEILING
import math

# Mapping between letter grades and GPA points
grade2gradept = {
    "A": 4.00, "A-": 3.67, "B+": 3.33, "B": 3.00, "B-": 2.67,
    "C+": 2.33, "C": 2.00, "D": 1.00, "F": 0
}

def get_grade_from_gpa(gpa, mapping=grade2gradept):
    """
    Given a GPA value, return the next higher letter grade above the floored grade.
    This is useful for displaying the required minimum grade category a student must aim for.
    
    Example: GPA 2.85 floors to B minus
    Next higher grade is B
    
    Returns: Letter grade string or None if already highest.
    """
    # Sort letter grades from highest GPA to lowest GPA
    sorted_grades = sorted(mapping.items(), key=lambda x: x[1], reverse=True)
    
    for i, (grade, value) in enumerate(sorted_grades):
        # Once GPA crosses a grade cutoff, return the grade above it
        if gpa >= value:
            # If at index 0, GPA already matches the highest A grade
            if i == 0:
                return None
            # Return next higher grade (previous index)
            return sorted_grades[i - 1][0]
    
    # If GPA is below every grade threshold
    return "F"

def calc_min_gpa(total_credits, completed_credits, curr_gpa, min_gpa):
    """
    Compute the average GPA needed on all remaining credits so that the final 
    cumulative GPA meets or exceeds the minimum requirement.
    Uses Decimal and ceiling rounding so the required GPA is never understated.
    """
    remaining_credits = total_credits - completed_credits
    
    # Total grade points required for graduation
    needed_points = min_gpa * total_credits
    
    # Grade points already earned
    current_points = curr_gpa * completed_credits
    
    # Points that must be earned across remaining credits
    points_needed = needed_points - current_points
    
    # Required GPA across remaining credits
    required_avg = Decimal(str(points_needed)) / Decimal(str(remaining_credits))
    
    # Round up to two decimals so requirement is never understated
    required_avg_ceiled = required_avg.quantize(Decimal("0.01"), rounding=ROUND_CEILING)
    
    return float(required_avg_ceiled)

def calc_min_gpa_next_sem(total_credits, completed_credits, curr_gpa, min_gpa, next_sem_credits):
    """
    Compute the minimum GPA needed next semester alone to reach the required 
    cumulative GPA by the end of that semester.
    """
    current_points = curr_gpa * completed_credits
    
    # Points required by the end of next semester
    target_points = min_gpa * (completed_credits + next_sem_credits)
    
    # Additional points needed next semester
    points_needed_next = target_points - current_points
    
    required_avg = Decimal(str(points_needed_next)) / Decimal(str(next_sem_credits))
    
    return float(required_avg)

def forbidden_grades(completed_credits, total_credits, curr_gpa, target_gpa=3.0, 
                     per_course_credits=3.0, grade2points=None):
    """
    Determine which grades a student cannot afford even once.
    
    Returns:
        forbidden_once: set of grades that cannot be taken even once
        max_count_per_grade: maximum number of times each grade is allowed
    """
    if grade2points is None:
        grade2points = grade2gradept
    
    remaining_credits = total_credits - completed_credits
    
    # No remaining credits means no restrictions
    if remaining_credits <= 0:
        return set(), {g: 0 for g in grade2points}
    
    # Number of remaining courses
    num_courses = remaining_credits / per_course_credits
    
    needed_points = target_gpa * total_credits
    current_points = curr_gpa * completed_credits
    required_remaining_points = needed_points - current_points
    
    # Already safe
    if required_remaining_points <= 0:
        return set(), {g: int(num_courses) for g in grade2points}
    
    # Impossible to graduate even with all As
    if required_remaining_points > 4.0 * remaining_credits:
        return set(grade2points.keys()), {g: 0 for g in grade2points}
    
    forbidden_once = set()
    max_count_per_grade = {}
    
    for grade, point_value in grade2points.items():
        # If taking one course with this grade makes graduation impossible
        points_if_one = point_value * per_course_credits + 4.0 * (remaining_credits - per_course_credits)
        
        if points_if_one < required_remaining_points:
            forbidden_once.add(grade)
        
        # Max number of times this grade can appear if all others are A
        if abs(4.0 - point_value) < 1e-9:  # If grade is A itself
            kmax = int(num_courses)
        else:
            kmax_float = (num_courses * 4.0 - (required_remaining_points / per_course_credits)) / (4.0 - point_value)
            kmax = int(max(0, min(num_courses, math.floor(kmax_float + 1e-9))))
        
        max_count_per_grade[grade] = kmax
    
    return forbidden_once, max_count_per_grade

# Main program
if __name__ == "__main__":
    try:
        # Read inputs interactively
        total_credit_hours = int(input("Enter total credit hours: "))
        completed_credit_hours = int(input("Enter total credit hours completed so far: "))
        current_gpa = float(input("Enter your current GPA: "))
        num_courses_next_sem = int(input("Enter number of courses in next semester: "))
        min_required_gpa = float(input("Enter minimum required GPA (default 3.0): ") or 3.0)
        per_course_credit = float(input("Enter credits per course (default 3): ") or 3)
        
        next_sem_credits = num_courses_next_sem * per_course_credit
        
        # Compute required GPAs
        min_gpa_next = calc_min_gpa_next_sem(total_credit_hours, completed_credit_hours, 
                                              current_gpa, min_required_gpa, next_sem_credits)
        min_gpa = calc_min_gpa(total_credit_hours, completed_credit_hours, 
                               current_gpa, min_required_gpa)
        
        # Handle basic validation
        if (min_gpa_next or min_gpa) < Decimal("0"):
            print("Wrong Input!")
        elif min_gpa > Decimal("4"):
            print("""
After reviewing your academic progress, it appears that you are currently not eligible to graduate.
To meet program requirements, please enroll in additional courses as advised by your department or advisor.
            """)
        elif min_gpa_next < Decimal("4"):
            print(f"""
According to University records, you currently have a cumulative GPA of {current_gpa}.
You must receive an average of {get_grade_from_gpa(min_gpa_next)} in the next semester courses to meet the GPA requirement.
            """)
        
        # Required GPA for all remaining courses
        print(f"""
According to University records, you currently have a cumulative GPA of {current_gpa}.
You must receive an average of {get_grade_from_gpa(min_gpa)} in the remaining courses to meet the GPA requirement.
        """)
        
        # Graduation risk and grade restrictions
        forbidden, max_allow = forbidden_grades(
            completed_credit_hours, total_credit_hours, current_gpa,
            min_required_gpa, per_course_credit, grade2gradept
        )
        
        print("\n--- Graduation Risk Analysis ---")
        if not forbidden:
            print("You can still graduate. No single grade type is fully forbidden.")
        else:
            print(f"You cannot afford to get any of these grades even once: {', '.join(forbidden)}")
        
        print("\nMaximum allowed count of each grade (assuming all others are A):")
        for g, c in sorted(max_allow.items(), key=lambda x: grade2gradept[x[0]], reverse=True):
            print(f"{g:>2}: {c} course(s) allowed")
        
        # Determine lowest allowed grade for all remaining courses
        nonforbidden = [g for g in grade2gradept if g not in forbidden]
        if nonforbidden:
            lowest_allowed = sorted(nonforbidden, key=lambda x: grade2gradept[x])[0]
            # New rule: do not print the line if lowest allowed grade is C, D or F
            if lowest_allowed not in {"C", "D", "F"}:
                print(f"""
Additionally you cannot afford to get less than {lowest_allowed} in any remaining course to meet the GPA requirement.
                """)
        else:
            print("""
You need to take more courses to be able to graduate
            """)
    
    except Exception as e:
        print(f"\nAn error occurred: {e}")
    
    finally:
        # THIS LINE KEEPS THE WINDOW OPEN
        input("\nPress Enter to exit...")