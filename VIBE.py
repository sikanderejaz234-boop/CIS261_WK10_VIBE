# Sikander Janjua
# CIS261
# WK10 VIBE Coding

"""Manage student test scores and grades."""

import os
import sys

FILE_NAME = "student_grades.txt"


def calculate_average(test1, test2, test3):
    """Return the average of three test scores."""
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    """Return the letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def get_menu_choice():
    """Read one menu key, allowing Escape to exit immediately."""
    print(
        "\n1. Add student\n"
        "2. Display all students\n"
        "3. Display class statistics\n"
        "4. Search by student name\n"
        "5. Save records\n"
        "Press 1-5 to choose (no Enter needed), or press ESC to exit."
    )
    if not sys.stdin.isatty():
        return input("Select an option: ").strip()

    if os.name == "nt":
        import msvcrt

        key = msvcrt.getch()
        if key in (b"\x00", b"\xe0"):
            msvcrt.getch()
        else:
            print(key.decode("utf-8", errors="ignore"))
            return key.decode("utf-8", errors="ignore").strip()
        return ""

    import termios
    import tty

    file_descriptor = sys.stdin.fileno()
    previous_settings = termios.tcgetattr(file_descriptor)
    try:
        tty.setraw(file_descriptor)
        key = sys.stdin.read(1)
        termios.tcflush(file_descriptor, termios.TCIFLUSH)
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)
    print(key if key != "\x1b" else "")
    return key.strip()


def get_nonempty_text(prompt):
    """Prompt until the user enters nonempty text without file delimiters."""
    while True:
        value = input(prompt).strip()
        if value and "|" not in value and "\n" not in value:
            return value
        print("Please enter a value that is not empty and does not contain '|'.")


def get_score(test_number):
    """Prompt for a valid test score between 0 and 100."""
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
            if 0 <= score <= 100:
                return score
            print("Score must be between 0 and 100.")
        except ValueError:
            print("Please enter a valid number.")


def add_student(students):
    """Collect a student record, calculate its average and grade, and add it."""
    name = get_nonempty_text("Enter student name: ")
    student_id = get_nonempty_text("Enter student ID: ")
    test1 = get_score(1)
    test2 = get_score(2)
    test3 = get_score(3)
    average = calculate_average(test1, test2, test3)
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": test1,
            "test2": test2,
            "test3": test3,
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Record added for {name}.")


def display_students(students):
    """Display all student records in a formatted table."""
    if not students:
        print("No student records to display. Add a student with option 1 first.")
        return

    print(
        f"{'Name':<22} {'ID':<14} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>9} {'Grade':>5}"
    )
    print("-" * 81)
    for student in students:
        print(
            f"{student['name'][:22]:<22} {student['id'][:14]:<14} "
            f"{student['test1']:>8.2f} {student['test2']:>8.2f} "
            f"{student['test3']:>8.2f} {student['average']:>9.2f} "
            f"{student['grade']:>5}"
        )


def display_statistics(students):
    """Display the highest, lowest, and overall class average."""
    if not students:
        print("No student records for statistics. Add a student with option 1 first.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students):
    """Find and display every student whose name matches, ignoring case."""
    name = get_nonempty_text("Enter the student name to search for: ")
    matches = [
        student for student in students
        if student["name"].casefold() == name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student named '{name}' was found.")


def save_students(students):
    """Save all student records as pipe-delimited lines."""
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|{student['test1']:.2f}|"
                    f"{student['test2']:.2f}|{student['test3']:.2f}|"
                    f"{student['average']:.2f}|{student['grade']}\n"
                )
        print(f"Saved {len(students)} student record(s) to {FILE_NAME}.")
    except OSError as error:
        print(f"Could not save student records: {error}")


def load_students():
    """Load valid student records from the pipe-delimited data file."""
    students = []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                try:
                    if len(fields) != 7 or not fields[0] or not fields[1]:
                        raise ValueError("expected seven fields and nonempty name/ID")
                    name, student_id = fields[:2]
                    test1, test2, test3 = map(float, fields[2:5])
                    if any(not 0 <= score <= 100 for score in (test1, test2, test3)):
                        raise ValueError("test scores must be between 0 and 100")
                    average = calculate_average(test1, test2, test3)
                    grade = calculate_grade(average)
                    students.append(
                        {
                            "name": name,
                            "id": student_id,
                            "test1": test1,
                            "test2": test2,
                            "test3": test3,
                            "average": average,
                            "grade": grade,
                        }
                    )
                except ValueError as error:
                    print(f"Skipping invalid record on line {line_number}: {error}")
    except FileNotFoundError:
        print(f"No existing {FILE_NAME} file found. Starting with an empty class.")
    except (OSError, UnicodeError) as error:
        print(f"Could not load student records: {error}")
    else:
        print(f"Loaded {len(students)} student record(s) from {FILE_NAME}.")
    return students


def main():
    """Load records and run the menu until the user presses Escape."""
    students = load_students()
    while True:
        choice = get_menu_choice()
        if choice == "\x1b" or choice.casefold() == "esc":
            save_students(students)
            print("Goodbye!")
            break
        if choice in ("\r", "\n", ""):
            continue
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            save_students(students)
        else:
            print("Invalid option. Choose 1-5 or press ESC to exit.")


if __name__ == "__main__":
    main()
