from decimal import Decimal, ROUND_CEILING
grade2gradept = {"A":	4.00,"A-":	3.67,"B+":	3.33,"B":	3.00,"B-":	2.67 ,"C+":	2.33 ,"C":	2.00,"D":	1.00,"F":	0}
def get_grade_from_gpa(gpa, mapping=grade2gradept):
    """
    Convert a GPA value to the nearest matching letter grade (flooring logic).
    
    This function looks up a numeric GPA (e.g., 3.6) and returns the 
    corresponding letter grade cutoff from the grade-to-grade-point mapping. 
    It selects the highest possible grade whose cutoff is less than or equal 
    to the given GPA (i.e., it floors the value to the closest grade).
    
    Parameters:
    gpa (float): The GPA value to be converted into a grade.
    mapping (dict): A dictionary mapping letter grades (str) to GPA values (float).
                    By default, uses the standard 4.0 scale (A = 4.0, A- = 3.67, etc.).
    
    Returns:
    str: The letter grade corresponding to the GPA input.
         If the GPA is below all thresholds, returns "F".
    """
    # Sort grades by their GPA values, highest first
    sorted_grades = sorted(mapping.items(), key=lambda x: x[1], reverse=True)

    # Loop through the sorted list
    for grade, value in sorted_grades:
        # If the GPA is greater or equal to this grade’s cutoff
        if gpa >= value:
            return grade  # return that grade immediately

    # If GPA is less than everything (e.g., -1), fallback
    return "F"

# def gpa_guidance(total_credit_hours, completed_credit_hours, current_gpa,
#                  num_courses_next_sem, min_required_gpa=3.0, credit_per_course=3):
#     """
#     Decision support tool for GPA planning.
    
#     Parameters:
#     total_credit_hours (int): Total credit hours required to graduate.
#     completed_credit_hours (int): Credit hours completed so far.
#     current_gpa (float): Current cumulative GPA.
#     num_courses_next_sem (int): Number of courses in the next semester.
#     min_required_gpa (float): Minimum required GPA to graduate (default 3.0).
#     credit_per_course (int): Credit hours per course (default 3).
    
#     Returns:
#     tuple: (min_avg_next_semester, min_avg_remainder)
#     """

#     # Current total grade points earned
#     current_grade_points = current_gpa * completed_credit_hours

#     # Remaining credits overall
#     remaining_credits = total_credit_hours - completed_credit_hours

#     # Next semester credits
#     next_semester_credits = num_courses_next_sem * credit_per_course + remaining_credits

#     # Total grade points required for graduation
#     required_total_grade_points = min_required_gpa * total_credit_hours

#     # Grade points still needed
#     grade_points_needed = required_total_grade_points - current_grade_points 

#     if grade_points_needed <= 0:
#         return (0, 0)  # Already meeting requirement

#     # Minimum average GPA needed across ALL remaining courses
#     min_avg_remainder = grade_points_needed / remaining_creditsOK bt recheck

#     # inimum average GPA needed in NEXT SEMESTER (assuming remaining semesters can balance after this)
#     !!!min_avg_next_semester = grade_points_needed / next_semester_creditschange

#     return round(min_avg_next_semester, 2), round(min_avg_remainder, 2)

def calc_min_gpa(total_credits, completed_credits, curr_gpa, min_gpa):
    """Compute the minimum average GPA needed across remaining credits.

    This function determines the average GPA a student must earn on the
    yet-to-be-completed credits in order to finish with at least the
    specified target cumulative GPA.

    Parameters:
    - total_credits (int | float): Total program credit hours required.
    - completed_credits (int | float): Credit hours already completed.
    - curr_gpa (float): Current cumulative GPA (e.g., 0.0–4.0 scale).
    - min_gpa (float): Target minimum cumulative GPA to achieve (e.g., 3.0).

    Returns:
    - float: Minimum average GPA required over the remaining credits,
      clamped to the 0.0–4.0 scale and rounded to two decimals.

    Notes:
    - Derivation:
      target_total_points = min_gpa * total_credits
      current_points      = curr_gpa * completed_credits
      points_needed       = target_total_points - current_points
      required_average    = points_needed / (total_credits - completed_credits)
    - This function assumes remaining credits > 0. The result is clamped to
      the 0.0–4.0 GPA scale and rounded to two decimal places for display.
    """

    # Credits still to be completed
    remaining_credits = total_credits - completed_credits

    # Minimum average GPA needed on remaining credits to reach the target
    # cumulative GPA by graduation, calculated using Decimal for precision.
    required_avg = (
        (Decimal(str(min_gpa)) * Decimal(str(total_credits))
         - Decimal(str(curr_gpa)) * Decimal(str(completed_credits)))
        / Decimal(str(remaining_credits))
    )

    # Clamp to valid GPA range [0.0, 4.0]
    if required_avg < Decimal("0"):
        required_avg = Decimal("0")
    elif required_avg > Decimal("4"):
        required_avg = Decimal("4")

    # Round up to two decimals to avoid understating the requirement
    required_avg_ceiled = required_avg.quantize(Decimal("0.01"), rounding=ROUND_CEILING)
    return float(required_avg_ceiled)

def grades(completed_credits, total_credits, curr_gpa, target_gpa, per_course_credits=3.0):
    grades = []
    
    def recursive(curr_credits, total_credits, curr_gpa, target_gpa, possible):
        if curr_credits == total_credits and curr_gpa>=3.0:
            grades.append(possible)
            return True
        elif curr_credits == total_credits and curr_gpa<3.0:
            return False
        if target_gpa>=4.0:
            return False
        
        for grade in grade2gradept.keys():
            cum_gpa = (curr_gpa * curr_credits + per_course_credits*grade2gradept[grade]) / (curr_credits + per_course_credits)
            if curr_credits+3 < total_credits:
                new_target_gpa = calc_min_gpa(total_credits, curr_credits+3, cum_gpa, 3.0)
                if new_target_gpa<=4.0:
                    recursive(curr_credits+3, total_credits, cum_gpa, target_gpa, possible+[grade])
                else:
                    return
            else:
                if recursive(curr_credits+3, total_credits, cum_gpa, target_gpa, possible+[grade]):
                    continue
                else:
                    return

        return grades
    
    return recursive(completed_credits, total_credits, curr_gpa, target_gpa, [])
        


if __name__ == "__main__":
    total_credit_hours = int(input("Enter total credit hours: "))
    completed_credit_hours = int(input("Enter total credit hours completed so far: "))
    current_gpa = float(input("Enter your current GPA: "))
    num_courses_next_sem = int(input("Enter number of courses in next semester: "))
    min_required_gpa = float(input("Enter minimum required GPA (default = 3.0): ") or 3.0)

    #min_next, min_remainder = gpa_guidance(total_credit_hours, completed_credit_hours,
    #                                       current_gpa, num_courses_next_sem, min_required_gpa)
    min_gpa = calc_min_gpa(total_credit_hours, completed_credit_hours, current_gpa, min_required_gpa)
    print(min_gpa)
    retList = grades(completed_credit_hours, total_credit_hours, current_gpa, min_gpa)

    for item in retList:
        print(item)
    exit()
    #grade_next = get_grade_from_gpa(min_next)
    #grade_remainder = get_grade_from_gpa(min_remainder)

    print(f"""
    According to University records, you currently have a cumulative GPA of {current_gpa}.This message is to alert you that we are monitoring your GPA.
    You must receive a {grade_next} or higher in the {num_courses_next_sem} courses next semester to meet the 3.0 GPA requirement.
    Additionally, You must receive a {grade_remainder} or higher in the remaining courses to meet the 3.0 GPA requirement.
    """)
    

    """
    minimum grade needed in next semester avg of all courses, the worst case scnario like you can not go beyond this 
    low grade they can not get
    based on remaining courses and current goa they can not get one or two Cs

    assume all As in remaining courses and change one of those As to  Cs if total is still below 3
    ese one Cs and two As
    worst case scnearios

    all the remianing courses as well 
    avg needed in the remaining courses, if they cant afford to get a low grade, for example one or more than one Cs

    if they cant bump up gpa in next semester eve ater geting A so need to decide for the remining coureses.
    minimize future maintenance
    long term availaibily
    executable file

    assuming they  get all As, multiply remin credit by 4 and follow same logic

    and if with all 4s in remaing couses it wount go above 3 so they will have to take an extra course

    for some its fine
    for some you can not get one or more cs or bs in next or remaining courses
    for some even if you get all As you need to take an extra course to be able to gradutae
    if you can not bump a your gpa next semester no matter what grade you get 
    """
