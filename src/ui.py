import os
import sys
import json
import csv
_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

class TerminalUI:

    @staticmethod
    def print_banner():
        print('\n' + '=' * 80)
        print('  AIUB-PathFinder | Academic Performance & Degree Intelligence System')
        print('  American International University-Bangladesh (AIUB) | Fall 2026-27')
        print('=' * 80)

    @staticmethod
    def print_menu():
        print('\n--- MASTER OPERATIONS MENU ---')
        print('  [G] Launch Full Native Desktop GUI Application')
        print('  [1] Student Profile & Degree Progress Summary')
        print('  [2] Statistical Overview & SGPA/CGPA Progression (NumPy Engine)')
        print('  [3] Visual Line Plot: CGPA vs Semesters Chart (Terminal 2D & Tkinter GUI)')
        print('  [4] Subject Domain Strength Analysis (ASCII Bar Diagram)')
        print('  [5] Next-Semester Predictive Forecaster & Interactive What-If Simulator')
        print('  [6] Prerequisite & Course Unlock Engine (Set-Theoretic Analysis)')
        print('  [7] Major Specialization Track Matcher (AI/DS vs SE vs Networks)')
        print('  [8] Export Complete Academic Audit (JSON & Summary Text)')
        print('  [0] Exit Application')
        print('-' * 80)

    @staticmethod
    def draw_bar_chart(label, value, max_val=4.0, bar_length=20):
        ratio = max(0.0, min(1.0, value / max_val if max_val > 0 else 0.0))
        filled_len = int(round(ratio * bar_length))
        empty_len = bar_length - filled_len
        bar = '█' * filled_len + '░' * empty_len
        return f'{label:<32} [{value:4.2f} / {max_val:.2f}]  {bar}'

    @classmethod
    def display_profile_summary(cls, profile):
        print('\n' + '=' * 80)
        print('  1. STUDENT PROFILE & DEGREE COMPLETION STATUS')
        print('=' * 80)
        print(f'  Student Name     : {profile.student_name}')
        print(f'  Student ID       : {profile.student_id}')
        print(f'  Degree Program   : {profile.degree}')
        print(f'  Completed Credits: {profile.completed_credits:.1f} / 148.0 Credits')
        print(f'  Current CGPA     : {profile.cgpa:.2f} / 4.00')
        pct = profile.completed_credits / 148.0 * 100.0
        bar = cls.draw_bar_chart('Degree Completion', pct, 100.0, 25)
        print(f'\n  {bar} ({pct:.1f}%)')
        in_progress = profile.get_in_progress_courses()
        print(f'\n  Currently Enrolled Courses (2026-2027 Fall): [{len(in_progress)} Courses | {sum((c.credits for c in in_progress)):.1f} Credits]')
        for c in in_progress:
            print(f'    • [{c.course_code:<7}] {c.course_name:<40} ({c.credits:.1f} Cr)')

    @classmethod
    def display_cgpa_line_chart(cls, profile):
        try:
            from src.chart_viewer import AcademicChartViewer
        except ModuleNotFoundError:
            from chart_viewer import AcademicChartViewer
        completed_sems = [s for s in profile.semesters if not s.is_current and s.cgpa > 0.0]
        if not completed_sems:
            print('\n  No completed semester records available to plot.')
            return
        sem_names = [s.semester_name for s in completed_sems]
        cgpa_vals = [s.cgpa for s in completed_sems]
        sgpa_vals = [s.sgpa for s in completed_sems]
        print('\n' + '=' * 80)
        print('  3. 2D COORDINATE VISUAL PLOT: CGPA vs SEMESTERS')
        print('=' * 80)
        print('  Cartesian coordinate plot rendering historical cumulative performance:\n')
        min_c = min(cgpa_vals)
        max_c = max(cgpa_vals)
        plot_min = max(2.0, round(min_c - 0.15, 2))
        plot_max = min(4.0, round(max_c + 0.1, 2))
        ascii_plot = AcademicChartViewer.render_ascii_line_plot(sem_names, cgpa_vals, y_label='CGPA', min_val=plot_min, max_val=plot_max, height=12)
        print(ascii_plot)
        print('\n  [SEMESTER LEGEND]')
        for i, (name, c_val, s_val) in enumerate(zip(sem_names, cgpa_vals, sgpa_vals), 1):
            print(f'    S{i}: {name:<22} | CGPA: {c_val:.2f} | SGPA: {s_val:.2f}')
        gui_choice = input('\n  Launch interactive Graphical Tkinter Window? [Y/n]: ').strip().lower()
        if gui_choice in ('', 'y', 'yes'):
            try:
                print('  Opening Tkinter graphical chart window (close window to return to console)...')
                AcademicChartViewer.show_graphical_window(sem_names, cgpa_vals, sgpa_vals, profile.student_name, profile.student_id)
            except Exception as e:
                print(f'  [Notice] Graphical window could not be opened: {e}')

    @classmethod
    def display_statistical_overview(cls, stats, progression):
        print('\n' + '=' * 80)
        print('  2. STATISTICAL OVERVIEW & SGPA/CGPA PROGRESSION (NUMPY ENGINE)')
        print('=' * 80)
        if not stats:
            print('  No completed semester data available.')
            return
        print('  [DESCRIPTIVE STATISTICS SUMMARY]')
        print(f"  • Total Semesters Evaluated : {stats['count']}")
        print(f"  • Mean SGPA                 : {stats['mean']:.3f}")
        print(f"  • Median SGPA               : {stats['median']:.3f}")
        print(f"  • Standard Deviation (σ)    : {stats['std_dev']:.3f}  ({stats['stability_rating']})")
        print(f"  • Variance                  : {stats['variance']:.4f}")
        print(f"  • Min SGPA / Max SGPA       : {stats['min_sgpa']:.2f} / {stats['max_sgpa']:.2f}")
        print(f"  • Percentiles (Q1, Q2, Q3)  : 25% = {stats['percentile_25']:.2f} | 50% = {stats['percentile_50']:.2f} | 75% = {stats['percentile_75']:.2f}")
        print(f"  • Peak Semester             : {stats['best_semester'][0]} (SGPA: {stats['best_semester'][1]:.2f})")
        print(f"  • Toughest Semester         : {stats['lowest_semester'][0]} (SGPA: {stats['lowest_semester'][1]:.2f})")
        print('\n  [SEMESTER-BY-SEMESTER CHRONOLOGICAL PROGRESSION TABLE]')
        print('  ' + '-' * 76)
        print(f"  {'Semester':<22} | {'Credits':<7} | {'SGPA':<6} | {'CGPA':<6} | {'Momentum':<24}")
        print('  ' + '-' * 76)
        for row in progression:
            print(f"  {row['semester']:<22} | {row['credits']:<7} | {row['sgpa']:<6} | {row['cgpa']:<6} | {row['momentum']:<24}")
        print('  ' + '-' * 76)
        print('\n  [SGPA TREND VISUALIZATION]')
        for row in progression:
            if row['status'] == 'Completed':
                val = float(row['sgpa'])
                bar = cls.draw_bar_chart(row['semester'], val, 4.0, 18)
                print(f'  {bar}')

    @classmethod
    def display_domain_strengths(cls, domain_results):
        print('\n' + '=' * 80)
        print('  3. SUBJECT DOMAIN STRENGTH ANALYSIS (HORIZONTAL BAR DIAGRAM)')
        print('=' * 80)
        print('  Evaluates academic performance across university subject departments:\n')
        sorted_domains = sorted(domain_results.values(), key=lambda d: d['domain_gpa'], reverse=True)
        for d in sorted_domains:
            bar_line = cls.draw_bar_chart(d['domain_name'], d['domain_gpa'], 4.0, 22)
            print(f"  {bar_line}  [{d['evaluation']}] ({d['total_credits']:.1f} Cr)")
        print('\n  [DOMAIN DETAILS & SAMPLE COURSES]')
        for d in sorted_domains:
            if d['course_count'] > 0:
                courses_sample = ', '.join(d['sample_courses'])
                print(f"  • {d['domain_name']} ({d['total_credits']:.1f} Cr, {d['course_count']} courses):")
                print(f'    Sample: {courses_sample}')

    @classmethod
    def display_forecaster_and_simulation(cls, forecast, analytics_engine, profile):
        print('\n' + '=' * 80)
        print('  4. NEXT-SEMESTER PREDICTIVE FORECASTER & WHAT-IF SIMULATOR')
        print('=' * 80)
        if 'error' in forecast:
            print(f"  [NOTE] {forecast['error']}")
            return
        print('  [NUMPY LINEAR TREND EXTRAPOLATION]')
        print(f"  • Linear Regression Slope (m): {forecast['linear_slope']:+.4f} per semester ({forecast['trend_direction']})")
        print(f"  • Trend-Projected SGPA       : {forecast['forecasted_sgpa']:.2f} / 4.00")
        print(f"  • 3-Semester Weighted Average: {forecast['weighted_recent_avg']:.2f} / 4.00")
        print(f"  • Projected Graduating CGPA  : {forecast['projected_cgpa_after_current']:.3f} (After current semester)")
        enrolled = profile.get_in_progress_courses()
        if not enrolled:
            print('\n  No currently enrolled courses detected to simulate.')
            return
        print(f"\n  [INTERACTIVE 'WHAT-IF' SIMULATION FOR CURRENT 5 COURSES]")
        print(f'  Current baseline CGPA: {profile.cgpa:.2f}')
        all_a_plus = {c.course_code: 'A+' for c in enrolled}
        res_a_plus = analytics_engine.simulate_current_semester_scenarios(all_a_plus)
        print(f'\n  Scenario A: If you earn all A+ (4.00 in all 5 courses):')
        print(f"    -> Semester SGPA: {res_a_plus['simulated_sgpa']:.2f} | New CGPA: {res_a_plus['new_projected_cgpa']:.3f} ({res_a_plus['cgpa_delta']})")
        all_a = {c.course_code: 'A' for c in enrolled}
        res_a = analytics_engine.simulate_current_semester_scenarios(all_a)
        print(f'  Scenario B: If you earn all A (3.75 in all 5 courses):')
        print(f"    -> Semester SGPA: {res_a['simulated_sgpa']:.2f} | New CGPA: {res_a['new_projected_cgpa']:.3f} ({res_a['cgpa_delta']})")
        trend_letter = 'A' if forecast['forecasted_sgpa'] >= 3.75 else 'B+'
        trend_sim = {c.course_code: trend_letter for c in enrolled}
        res_trend = analytics_engine.simulate_current_semester_scenarios(trend_sim)
        print(f'  Scenario C: Based on linear trend ({trend_letter} average):')
        print(f"    -> Semester SGPA: {res_trend['simulated_sgpa']:.2f} | New CGPA: {res_trend['new_projected_cgpa']:.3f} ({res_trend['cgpa_delta']})")

    @classmethod
    def display_course_unlocks(cls, curr_engine, completed_codes, current_codes):
        print('\n' + '=' * 80)
        print('  5. PREREQUISITE & COURSE UNLOCK ENGINE (SET-THEORETIC ANALYSIS)')
        print('=' * 80)
        unlocked_core = [c for c in curr_engine.get_unlocked_core_courses(completed_codes) if c.course_code not in current_codes]
        unlocked_electives = [c for c in curr_engine.get_unlocked_electives(completed_codes) if c.course_code not in current_codes]
        print(f'  [1. REMAINING CORE COURSES UNLOCKED RIGHT NOW: {len(unlocked_core)} Courses]')
        for c in unlocked_core:
            print(f'    • {c.get_summary()}')
        print(f'\n  [2. ELIGIBLE ELECTIVES UNLOCKED RIGHT NOW: {len(unlocked_electives)} Courses]')
        for c in unlocked_electives[:12]:
            print(f'    • {c.get_summary()}')
        if len(unlocked_electives) > 12:
            print(f'      ... and {len(unlocked_electives) - 12} more eligible electives.')
        post_unlock = curr_engine.simulate_post_current_unlocks(completed_codes, current_codes)
        print(f"\n  [3. NEW COURSES UNLOCKED ONCE CURRENT SEMESTER IS PASSED: {post_unlock['total_newly_unlocked']} Courses]")
        for c in post_unlock['newly_unlocked_core']:
            print(f"    ★ CORE:     [{c.course_code}] {c.course_name} (Prereqs: {', '.join(c.prerequisites)})")
        for c in post_unlock['newly_unlocked_electives']:
            print(f"    ★ ELECTIVE: [{c.course_code}] {c.course_name} (Prereqs: {', '.join(c.prerequisites)})")

    @classmethod
    def display_specialization_tracks(cls, rankings):
        print('\n' + '=' * 80)
        print('  6. MAJOR SPECIALIZATION TRACK MATCHER')
        print('=' * 80)
        print('  Evaluates foundation performance to match optimal BScCSE Major Specialization:\n')
        for idx, r in enumerate(rankings, 1):
            bar = cls.draw_bar_chart(f"#{idx} {r['title'][:28]}", r['match_score'], 100.0, 18)
            print(f"  {bar} % | GPA: {r['foundation_gpa']:.2f} [{r['fit_label']}]")
            print(f"     Description: {r['description']}")
            print(f"     Foundations Cleared: {r['taken_foundations_count']} | Unlocked Electives: {r['unlocked_electives_count']}")
            unlocked_names = [f'{c.course_code} ({c.course_name})' for c in r['unlocked_electives'][:3]]
            print(f"     Top Unlocked Options: {', '.join(unlocked_names)}")
            print('  ' + '-' * 76)

    @classmethod
    def export_audit_report(cls, profile, stats, domain_results, output_path):
        data = {'student_profile': {'name': profile.student_name, 'id': profile.student_id, 'degree': profile.degree, 'completed_credits': profile.completed_credits, 'cgpa': profile.cgpa}, 'statistics': stats, 'domain_strengths': {k: {'gpa': v['domain_gpa'], 'credits': v['total_credits']} for k, v in domain_results.items()}, 'completed_courses_count': len(profile.get_completed_courses_list()), 'in_progress_courses': [{'code': c.course_code, 'name': c.course_name, 'credits': c.credits} for c in profile.get_in_progress_courses()]}
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        print(f'\n  [SUCCESS] Academic Audit successfully exported to: {output_path}')
