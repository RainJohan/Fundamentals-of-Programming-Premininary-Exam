from flask import Flask, request, render_template

app = Flask(__name__)

# Function to compute grade
def compute_grade(absences, exam, quizzes, requirements, recitation):
    if absences is None: 
        return None, False
    # If absences 4 or more → automatic fail
    if absences >= 4:
        return 0, True
    # Attendance calculation
    attendance = 100 - (absences * 10)
    # Class standing calculation
    class_standing = (0.4 * quizzes) + (0.3 * requirements) + (0.3 * recitation)
    # Final grade formula
    grade = round((0.6 * exam) + (0.1 * attendance) + (0.3 * class_standing), 2)
    return grade, False

# Main route
@app.route("/", methods=["GET", "POST"])
def calculate():
    # Default values
    prelim = midterm = finals = overall = None
    failed = False
    need_75 = need_90 = None
    target_period = None
    error = None

    if request.method == "POST":
        try:
            # --- Prelim grades ---
            prelim, fail_prelim = compute_grade(
                int(request.form["prelim_absences"]),
                float(request.form["prelim_exam"]),
                float(request.form["prelim_quizzes"]),
                float(request.form["prelim_requirements"]),
                float(request.form["prelim_recitation"])
            )
            failed = fail_prelim

            # Check if midterm or final inputs are filled
            midterm_filled = any([
                request.form.get("midterm_absences"),
                request.form.get("midterm_exam"),
                request.form.get("midterm_quizzes"),
                request.form.get("midterm_requirements"),
                request.form.get("midterm_recitation")
            ])
            final_filled = any([
                request.form.get("final_absences"),
                request.form.get("final_exam"),
                request.form.get("final_quizzes"),
                request.form.get("final_requirements"),
                request.form.get("final_recitation")
            ])
            
            # If final is given but midterm missing → show error
            if final_filled and not midterm_filled:
                return render_template("index.html",
                                       error="You must fill Midterm grades if Final grades are provided.",
                                       prelim=None, midterm=None, finals=None, overall=None,
                                       need_75=None, need_90=None, target_period=None,
                                       request=request)

            # --- Midterm grades ---
            if request.form.get("midterm_exam"):
                midterm, fail_midterm = compute_grade(
                    int(request.form["midterm_absences"]),
                    float(request.form["midterm_exam"]),
                    float(request.form["midterm_quizzes"]),
                    float(request.form["midterm_requirements"]),
                    float(request.form["midterm_recitation"])
                )
                failed = failed or fail_midterm

            # --- Final grades ---
            if request.form.get("final_exam"):
                finals, fail_finals = compute_grade(
                    int(request.form["final_absences"]),
                    float(request.form["final_exam"]),
                    float(request.form["final_quizzes"]),
                    float(request.form["final_requirements"]),
                    float(request.form["final_recitation"])
                )
                failed = failed or fail_finals

            # --- Compute overall average ---
            grades = [g for g in [prelim, midterm, finals] if g is not None]
            if grades:
                overall = round(sum(grades) / len(grades), 2)

            # --- Compute needed grades ---
            if prelim is not None and midterm is None and finals is None:
                # Only prelim done → need midterm + finals
                need_75_each = round(((75 * 3) - prelim) / 2, 2)
                need_90_each = round(((90 * 3) - prelim) / 2, 2)
                need_75 = f"Midterm: {need_75_each}, Final: {need_75_each}"
                need_90 = f"Midterm: {need_90_each}, Final: {need_90_each}"
                target_period = "Midterm and Final grades"

            elif prelim is not None and midterm is not None and finals is None:
                # Prelim + Midterm done → need finals
                need_75_final = round((75 * 3) - (prelim + midterm), 2)
                need_90_final = round((90 * 3) - (prelim + midterm), 2)
                need_75 = f"Final: {need_75_final}"
                need_90 = f"Final: {need_90_final}"
                target_period = "Final grade"

        except Exception as e:
            # Error handling
            print("Error:", e)
            error = "Invalid input. Please check your entries."

    # Render the template with all values
    return render_template("index.html",
                           prelim=prelim,
                           midterm=midterm,
                           finals=finals,
                           overall=overall,
                           failed=failed,
                           need_75=need_75,
                           need_90=need_90,
                           target_period=target_period,
                           error=error,
                           request=request)

# Run the app
if __name__ == "__main__":
    app.run(debug=True)