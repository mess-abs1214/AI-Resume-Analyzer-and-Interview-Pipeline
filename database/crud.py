from database.database import get_connection


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, full_name, email, role, created_at
        FROM users
        ORDER BY created_at DESC
    """)

    users = cursor.fetchall()
    conn.close()

    return users


def count_users_by_role(role):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users WHERE role = ?", (role,))
    count = cursor.fetchone()[0]

    conn.close()
    return count


def count_all_users():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]

    conn.close()
    return count

def save_resume_history(user_id, resume_name, resume_path, ats_score, detected_skills, missing_skills, feedback):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO resume_history 
        (user_id, resume_name, resume_path, ats_score, detected_skills, missing_skills, feedback)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        resume_name,
        resume_path,
        ats_score,
        detected_skills,
        missing_skills,
        feedback
    ))

    conn.commit()
    conn.close()


def get_resume_history(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, resume_name, ats_score, detected_skills, missing_skills, feedback, created_at
        FROM resume_history
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))

    rows = cursor.fetchall()
    conn.close()

    return rows

import json


def save_job_recommendation_history(user_id, resume_name, top_n, method, recommendations):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO job_recommendation_history
        (user_id, resume_name, top_n, method)
        VALUES (?, ?, ?, ?)
    """, (user_id, resume_name, top_n, method))

    history_id = cursor.lastrowid

    for _, row in recommendations.iterrows():
        cursor.execute("""
            INSERT INTO recommended_jobs
            (
                history_id,
                job_title,
                company,
                similarity_score,
                ats_score,
                hybrid_score,
                missing_skills,
                job_description
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            history_id,
            str(row.get("job_title", row.get("title", ""))),
            str(row.get("company", "")),
            float(row.get("similarity_score", 0) or 0),
            float(row.get("ats_score", 0) or 0),
            float(row.get("hybrid_score", row.get("final_score", 0)) or 0),
            json.dumps(row.get("missing_skills", []), default=str),
            str(row.get("job_description", row.get("description", "")))
        ))

    conn.commit()
    conn.close()

    return history_id


def get_job_recommendation_history(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM job_recommendation_history
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))

    rows = cursor.fetchall()
    conn.close()

    return rows


def get_recommended_jobs_by_history(history_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM recommended_jobs
        WHERE history_id = ?
        ORDER BY hybrid_score DESC
    """, (history_id,))

    rows = cursor.fetchall()
    conn.close()

    return rows

def create_job(title, company, description, skills, experience, salary, created_by):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO jobs 
        (title, company, description, skills, experience, salary, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (title, company, description, skills, experience, salary, created_by))

    conn.commit()
    conn.close()


def get_hr_jobs(hr_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM jobs
        WHERE created_by = ?
        ORDER BY created_at DESC
    """, (hr_id,))

    jobs = cursor.fetchall()
    conn.close()

    return jobs


def get_all_jobs_from_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT jobs.*, users.full_name AS hr_name
        FROM jobs
        LEFT JOIN users ON jobs.created_by = users.id
        ORDER BY jobs.created_at DESC
    """)

    jobs = cursor.fetchall()
    conn.close()

    return jobs

def apply_to_job(candidate_id, job_id, resume_name, resume_path, ats_score, semantic_score, overall_score):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO applications
        (candidate_id, job_id, resume_name, resume_path, ats_score, semantic_score, overall_score, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Applied')
    """, (
        candidate_id,
        job_id,
        resume_name,
        resume_path,
        ats_score,
        semantic_score,
        overall_score
    ))

    conn.commit()
    conn.close()


def get_candidate_applications(candidate_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            applications.*,
            jobs.title AS job_title,
            jobs.company AS company
        FROM applications
        JOIN jobs ON applications.job_id = jobs.id
        WHERE applications.candidate_id = ?
        ORDER BY applications.applied_at DESC
    """, (candidate_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_applications_for_hr(hr_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            applications.*,
            users.full_name AS candidate_name,
            users.email AS candidate_email,
            jobs.title AS job_title,
            jobs.company AS company
        FROM applications
        JOIN users ON applications.candidate_id = users.id
        JOIN jobs ON applications.job_id = jobs.id
        WHERE jobs.created_by = ?
        ORDER BY applications.overall_score DESC
    """, (hr_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_applications():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            applications.*,
            users.full_name AS candidate_name,
            users.email AS candidate_email,
            jobs.title AS job_title,
            jobs.company AS company
        FROM applications
        JOIN users ON applications.candidate_id = users.id
        JOIN jobs ON applications.job_id = jobs.id
        ORDER BY applications.applied_at DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def update_application_status(application_id, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE applications
        SET status = ?
        WHERE id = ?
    """, (status, application_id))

    conn.commit()
    conn.close()


def count_applications():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM applications")
    count = cursor.fetchone()[0]

    conn.close()
    return count


def count_applications_by_status(status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM applications WHERE status = ?", (status,))
    count = cursor.fetchone()[0]

    conn.close()
    return count

def schedule_interview(application_id, interview_date, interview_time, interview_mode, meeting_link, email_message):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO interviews
        (application_id, interview_date, interview_time, interview_mode, meeting_link, email_message)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        application_id,
        interview_date,
        interview_time,
        interview_mode,
        meeting_link,
        email_message
    ))

    cursor.execute("""
        UPDATE applications
        SET status = 'Interview'
        WHERE id = ?
    """, (application_id,))

    conn.commit()
    conn.close()


def update_interview_feedback(interview_id, feedback, decision):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE interviews
        SET feedback = ?, decision = ?
        WHERE id = ?
    """, (feedback, decision, interview_id))

    cursor.execute("""
        SELECT application_id FROM interviews WHERE id = ?
    """, (interview_id,))
    row = cursor.fetchone()

    if row:
        application_id = row["application_id"]

        if decision == "Hired":
            status = "Hired"
        elif decision == "Rejected":
            status = "Rejected"
        else:
            status = "Interview"

        cursor.execute("""
            UPDATE applications
            SET status = ?
            WHERE id = ?
        """, (status, application_id))

    conn.commit()
    conn.close()


def get_interviews_for_hr(hr_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            interviews.*,
            applications.id AS app_id,
            applications.overall_score,
            applications.status,
            users.full_name AS candidate_name,
            users.email AS candidate_email,
            jobs.title AS job_title,
            jobs.company
        FROM interviews
        JOIN applications ON interviews.application_id = applications.id
        JOIN users ON applications.candidate_id = users.id
        JOIN jobs ON applications.job_id = jobs.id
        WHERE jobs.created_by = ?
        ORDER BY interviews.created_at DESC
    """, (hr_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_interviews():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            interviews.*,
            applications.id AS app_id,
            applications.overall_score,
            applications.status,
            users.full_name AS candidate_name,
            users.email AS candidate_email,
            jobs.title AS job_title,
            jobs.company
        FROM interviews
        JOIN applications ON interviews.application_id = applications.id
        JOIN users ON applications.candidate_id = users.id
        JOIN jobs ON applications.job_id = jobs.id
        ORDER BY interviews.created_at DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def create_question(question, category, difficulty, created_by):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO question_bank
        (question, category, difficulty, created_by)
        VALUES (?, ?, ?, ?)
    """, (question, category, difficulty, created_by))

    conn.commit()
    conn.close()


def get_question_bank():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM question_bank
        ORDER BY created_at DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def assign_question_to_application(application_id, question_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO assigned_questions
        (application_id, question_id)
        VALUES (?, ?)
    """, (application_id, question_id))

    conn.commit()
    conn.close()


def get_assigned_questions(application_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT question_bank.*
        FROM assigned_questions
        JOIN question_bank ON assigned_questions.question_id = question_bank.id
        WHERE assigned_questions.application_id = ?
        ORDER BY assigned_questions.created_at DESC
    """, (application_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def count_interviews():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM interviews")
    count = cursor.fetchone()[0]

    conn.close()
    return count

def delete_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))

    conn.commit()
    conn.close()


def delete_job(job_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM jobs WHERE id = ?", (job_id,))

    conn.commit()
    conn.close()


def delete_application(application_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM applications WHERE id = ?", (application_id,))

    conn.commit()
    conn.close()


def delete_interview(interview_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM interviews WHERE id = ?", (interview_id,))

    conn.commit()
    conn.close()


def delete_question(question_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM assigned_questions WHERE question_id = ?", (question_id,))
    cursor.execute("DELETE FROM question_bank WHERE id = ?", (question_id,))

    conn.commit()
    conn.close()


def get_all_jobs_admin():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            jobs.*,
            users.full_name AS hr_name,
            users.email AS hr_email
        FROM jobs
        LEFT JOIN users ON jobs.created_by = users.id
        ORDER BY jobs.created_at DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_questions_admin():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            question_bank.*,
            users.full_name AS created_by_name
        FROM question_bank
        LEFT JOIN users ON question_bank.created_by = users.id
        ORDER BY question_bank.created_at DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows

def count_jobs():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM jobs")
    count = cursor.fetchone()[0]

    conn.close()
    return count

def count_questions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM question_bank")
    count = cursor.fetchone()[0]

    conn.close()
    return count


def get_application_status_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT status, COUNT(*) AS total
        FROM applications
        GROUP BY status
        ORDER BY total DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_job_application_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            jobs.title AS job_title,
            jobs.company AS company,
            COUNT(applications.id) AS total_applications,
            AVG(applications.overall_score) AS avg_score
        FROM jobs
        LEFT JOIN applications ON jobs.id = applications.job_id
        GROUP BY jobs.id
        ORDER BY total_applications DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_score_distribution():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            ats_score,
            semantic_score,
            overall_score,
            status
        FROM applications
        WHERE overall_score IS NOT NULL
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_hr_activity_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            users.full_name AS hr_name,
            users.email AS hr_email,
            COUNT(DISTINCT jobs.id) AS total_jobs,
            COUNT(applications.id) AS total_applications
        FROM users
        LEFT JOIN jobs ON users.id = jobs.created_by
        LEFT JOIN applications ON jobs.id = applications.job_id
        WHERE users.role = 'HR'
        GROUP BY users.id
        ORDER BY total_jobs DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_recent_applications(limit=10):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            applications.id,
            users.full_name AS candidate_name,
            jobs.title AS job_title,
            jobs.company,
            applications.overall_score,
            applications.status,
            applications.applied_at
        FROM applications
        JOIN users ON applications.candidate_id = users.id
        JOIN jobs ON applications.job_id = jobs.id
        ORDER BY applications.applied_at DESC
        LIMIT ?
    """, (limit,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_interview_decision_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT decision, COUNT(*) AS total
        FROM interviews
        GROUP BY decision
        ORDER BY total DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows

def save_or_update_candidate_profile(user_id, phone, location, linkedin, github, portfolio, summary, skills, education, experience):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM candidate_profiles WHERE user_id = ?", (user_id,))
    existing = cursor.fetchone()

    if existing:
        cursor.execute("""
            UPDATE candidate_profiles
            SET phone = ?, location = ?, linkedin = ?, github = ?, portfolio = ?,
                summary = ?, skills = ?, education = ?, experience = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (
            phone, location, linkedin, github, portfolio,
            summary, skills, education, experience, user_id
        ))
    else:
        cursor.execute("""
            INSERT INTO candidate_profiles
            (user_id, phone, location, linkedin, github, portfolio, summary, skills, education, experience)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id, phone, location, linkedin, github, portfolio,
            summary, skills, education, experience
        ))

    conn.commit()
    conn.close()


def get_candidate_profile(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM candidate_profiles
        WHERE user_id = ?
    """, (user_id,))

    row = cursor.fetchone()
    conn.close()
    return row


def save_candidate_resume(user_id, resume_name, resume_path, is_default=0):
    conn = get_connection()
    cursor = conn.cursor()

    if is_default:
        cursor.execute("""
            UPDATE candidate_resumes
            SET is_default = 0
            WHERE user_id = ?
        """, (user_id,))

    cursor.execute("""
        INSERT INTO candidate_resumes
        (user_id, resume_name, resume_path, is_default)
        VALUES (?, ?, ?, ?)
    """, (user_id, resume_name, resume_path, is_default))

    conn.commit()
    conn.close()


def get_candidate_resumes(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM candidate_resumes
        WHERE user_id = ?
        ORDER BY is_default DESC, uploaded_at DESC
    """, (user_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def set_default_resume(user_id, resume_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE candidate_resumes
        SET is_default = 0
        WHERE user_id = ?
    """, (user_id,))

    cursor.execute("""
        UPDATE candidate_resumes
        SET is_default = 1
        WHERE id = ? AND user_id = ?
    """, (resume_id, user_id))

    conn.commit()
    conn.close()


def delete_candidate_resume(user_id, resume_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM candidate_resumes
        WHERE id = ? AND user_id = ?
    """, (resume_id, user_id))

    conn.commit()
    conn.close()


def get_default_resume(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM candidate_resumes
        WHERE user_id = ? AND is_default = 1
        LIMIT 1
    """, (user_id,))

    row = cursor.fetchone()
    conn.close()
    return row

def update_job(job_id, title, company, description, skills, experience, salary, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE jobs
        SET title = ?, company = ?, description = ?, skills = ?, 
            experience = ?, salary = ?, status = ?
        WHERE id = ?
    """, (title, company, description, skills, experience, salary, status, job_id))

    conn.commit()
    conn.close()


def get_job_by_id(job_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM jobs
        WHERE id = ?
    """, (job_id,))

    row = cursor.fetchone()
    conn.close()
    return row


def get_applicants_by_job(job_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            applications.*,
            users.full_name AS candidate_name,
            users.email AS candidate_email,
            jobs.title AS job_title,
            jobs.company AS company
        FROM applications
        JOIN users ON applications.candidate_id = users.id
        JOIN jobs ON applications.job_id = jobs.id
        WHERE applications.job_id = ?
        ORDER BY applications.overall_score DESC
    """, (job_id,))

    rows = cursor.fetchall()
    conn.close()
    return rows


def count_applicants_by_job(job_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM applications
        WHERE job_id = ?
    """, (job_id,))

    count = cursor.fetchone()[0]
    conn.close()
    return count


def get_job_score_summary(job_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            AVG(ats_score) AS avg_ats,
            AVG(semantic_score) AS avg_semantic,
            AVG(overall_score) AS avg_overall,
            MAX(overall_score) AS max_overall,
            MIN(overall_score) AS min_overall
        FROM applications
        WHERE job_id = ?
    """, (job_id,))

    row = cursor.fetchone()
    conn.close()
    return row
