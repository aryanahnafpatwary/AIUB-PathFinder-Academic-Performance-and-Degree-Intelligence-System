"""Self-contained regression tests for the refactored AIUB-PathFinder core."""

import csv
import json
import os
import tempfile
import unittest
from pathlib import Path

from desktop_app import PathFinderBridge
from src.analytics import AcademicAnalyticsEngine
from src.chart_viewer import AcademicChartViewer
from src.curriculum_engine import CurriculumEngine
from src.models import (
    AcademicCourse,
    CompletedCourse,
    CurriculumCourse,
    SemesterRecord,
    StudentAcademicProfile,
)
from src.report_parser import GradeReportParser
from src.ui import TerminalUI


REPORT_TEXT = """ID Number : 23-10000-1
Student Name : EXAMPLE STUDENT
Credit Completed : 6.00
CGPA : 3.75
Course : BSc in Computer Science & Engineering
*** 2024-2025, Fall
12345 INTRODUCTION TO PROGRAMMING 3.00 A A A 11.25 VAL Y
11.25 3.00 3.75 3.75
*** 2024-2025, Spring
23456 DIFFERENTIAL CALCULUS 3.00 A A A 11.25 VAL Y
11.25 3.00 3.75 3.75
*** 2025-2026, Fall
34567 PROGRAMMING IN PYTHON 3.00 - - - 0.00 VAL Y
0.00 0.00 0.00 3.75
"""

CATALOG_ROWS = [
    [309, "BSc in CSE", "Semester 1", "CSC1102", "INTRODUCTION TO PROGRAMMING", 3.0, ""],
    [309, "BSc in CSE", "Semester 2", "CSC1205", "OBJECT ORIENTED PROGRAMMING 1", 3.0, "CSC1102"],
    [309, "BSc in CSE", "Semester 4", "CSC2108", "DATABASE MANAGEMENT", 3.0, "CSC1205"],
    [309, "BSc in CSE", "Semester 5", "MAT3103", "STATISTICS", 3.0, ""],
    [338, "BSc in CSE", "Elective", "CSC4180", "INTRODUCTION TO DATA SCIENCE", 3.0, "CSC2108"],
    [338, "BSc in CSE", "Elective", "CSC4233", "NATURAL LANGUAGE PROCESSING", 3.0, "CSC4162"],
]


class TestPathFinder(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        (self.base / "data").mkdir()
        self.csv_path = self.base / "data" / "aiub_curriculum.csv"
        with self.csv_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Curriculum No", "Curriculum", "Semester", "Course Code",
                             "Course Name", "Total Credits", "Prerequisites"])
            writer.writerows(CATALOG_ROWS)
        self.report_path = self.base / "data" / "sample_grade_report.txt"
        self.report_path.write_text(REPORT_TEXT, encoding="utf-8")
        self.curriculum = CurriculumEngine(str(self.csv_path))
        lookup = {c.course_name: c.course_code for c in self.curriculum.catalog.values()}
        lookup["DIFFERENTIAL CALCULUS"] = "MAT1102"
        lookup["PROGRAMMING IN PYTHON"] = "CSC4162"
        self.parser = GradeReportParser(lookup)
        self.profile = self.parser.parse_file(str(self.report_path))
        self.analytics = AcademicAnalyticsEngine(self.profile)

    def test_course_encapsulation_and_grade_simulation(self):
        course = AcademicCourse("CSC1102", "Intro", 3)
        self.assertEqual(course.credits, 3.0)
        with self.assertRaises(ValueError):
            course.credits = -2
        with self.assertRaises(TypeError):
            course.credits = "two"
        current = CompletedCourse("CSC4162", "Python", 3)
        self.assertTrue(current.is_in_progress)
        current.simulate_grade("B+")
        self.assertTrue(current.is_passed())
        self.assertAlmostEqual(current.calculate_weighted_points(), 10.5)
        current.simulate_grade("F")
        self.assertFalse(current.is_passed())
        self.assertEqual(current.earned_credits, 0.0)
        with self.assertRaises(ValueError):
            current.simulate_grade("A++")

    def test_course_prerequisites_and_domain(self):
        course = CurriculumCourse(309, "BSc", "Semester 2", "CSC1205", "OOP", 3, "CSC1102")
        self.assertFalse(course.is_unlocked(set()))
        self.assertTrue(course.is_unlocked({"CSC1102"}))
        self.assertEqual(course.missing_prerequisites(set()), {"CSC1102"})
        course.domain = "CS_CORE"
        with self.assertRaises(ValueError):
            course.domain = "NOT_A_DOMAIN"

    def test_parser_and_profile_setters(self):
        self.assertEqual(self.profile.student_id, "23-10000-1")
        self.assertEqual(self.profile.student_name, "EXAMPLE STUDENT")
        self.assertEqual(self.profile.cgpa, 3.75)
        self.assertEqual(len(self.profile.semesters), 3)
        self.assertEqual(len(self.profile.get_in_progress_courses()), 1)
        self.assertEqual(len(self.profile.get_completed_courses_list()), 2)
        self.assertIn("CSC4162", [c.course_code for c in self.profile.get_in_progress_courses()])
        self.assertEqual(self.profile.get_completed_course_codes(), {"CSC1102", "MAT1102"})
        self.profile.cgpa = 3.8
        self.assertAlmostEqual(self.profile.cgpa, 3.8)
        with self.assertRaises(ValueError):
            self.profile.cgpa = 5

    def test_unknown_course_code_is_unique_and_stable(self):
        text = REPORT_TEXT.replace("PROGRAMMING IN PYTHON", "SOME UNKNOWN COURSE")
        parser = GradeReportParser({})
        profile = parser.parse_text(text)
        self.assertEqual(profile.get_in_progress_courses()[0].course_code, "GEN34567")

    def test_analytics_prediction_and_simulation(self):
        stats = self.analytics.compute_statistical_overview()
        self.assertEqual(stats["count"], 2)
        self.assertEqual(stats["mean"], 3.75)
        self.assertEqual(len(self.analytics.generate_sgpa_progression_table()), 3)
        forecast = self.analytics.forecast_next_semester_sgpa()
        self.assertNotIn("error", forecast)
        self.assertAlmostEqual(forecast["forecasted_sgpa"], 3.75)
        simulation = self.analytics.simulate_current_semester_scenarios({"CSC4162": "A+"})
        self.assertAlmostEqual(simulation["simulated_sgpa"], 4.0)
        self.assertGreater(simulation["new_projected_cgpa"], 3.75)
        failed = self.analytics.simulate_current_semester_scenarios({"CSC4162": "F"})
        self.assertEqual(failed["simulated_sgpa"], 0.0)
        with self.assertRaises(ValueError):
            self.analytics.simulate_current_semester_scenarios({"CSC4162": "Z"})

    def test_no_history_or_courses_are_safe(self):
        profile = StudentAcademicProfile("00-00000-0", "New Student")
        engine = AcademicAnalyticsEngine(profile)
        self.assertEqual(engine.compute_statistical_overview(), {})
        self.assertIn("error", engine.forecast_next_semester_sgpa())
        self.assertEqual(engine.simulate_current_semester_scenarios({})["new_projected_cgpa"], 0.0)

    def test_post_current_unlocks_and_specialization(self):
        current = {"CSC1205"}
        completed = {"CSC1102"}
        future = self.curriculum.simulate_post_current_unlocks(completed, current)
        self.assertIn("CSC2108", {c.course_code for c in future["newly_unlocked_core"]})
        self.assertNotIn("CSC1205", {c.course_code for c in future["newly_unlocked_core"]})
        ranks = self.curriculum.evaluate_specialization_tracks([], completed, current)
        self.assertEqual(len(ranks), 4)

    def test_bridge_dashboard_and_audit_export(self):
        bridge = PathFinderBridge(self.profile, self.analytics, self.curriculum, self.parser, str(self.base))
        response = bridge.get_dashboard_data()
        self.assertEqual(response["student_id"], "23-10000-1")
        self.assertEqual(response["catalog_count"], len(CATALOG_ROWS))
        self.assertIn("forecasted_sgpa", response["forecast"])
        self.assertIn("newly_unlocked", response)
        grades = bridge.simulate_grades({"CSC4162": "A+"})
        self.assertEqual(grades["simulated_sgpa"], 4.0)
        result = bridge.export_audit()
        self.assertEqual(result["status"], "ok")
        export_path = Path(result["path"])
        self.assertTrue(export_path.exists())
        content = json.loads(export_path.read_text(encoding="utf-8"))
        self.assertEqual(content["student_profile"]["id"], "23-10000-1")

    def test_export_to_filename_only(self):
        old_cwd = os.getcwd()
        try:
            os.chdir(self.base)
            TerminalUI.export_audit_report(
                self.profile, self.analytics.compute_statistical_overview(),
                self.analytics.compute_domain_strengths(self.curriculum.domain_map),
                "audit.json",
            )
            self.assertTrue((self.base / "audit.json").exists())
        finally:
            os.chdir(old_cwd)

    def test_ascii_chart(self):
        plot = AcademicChartViewer.render_ascii_line_plot(
            ["S1", "S2", "S3"], [3.8, 3.9, 3.75], "CGPA", 3.5, 4.0, 9
        )
        self.assertIn("semesters", plot)
        self.assertIn("S3", plot)


if __name__ == "__main__":
    unittest.main()
