from __future__ import annotations

import streamlit as st

from core import CiCdSimulator


def get_simulator() -> CiCdSimulator:
    if "simulator" not in st.session_state:
        st.session_state.simulator = CiCdSimulator()
    return st.session_state.simulator


def render_pipeline(stages: list[str]) -> None:
    stage_flow = " -> ".join(stages)
    st.code(stage_flow, language="text")


def main() -> None:
    st.set_page_config(page_title="CI/CD Simulator", layout="wide")
    simulator = get_simulator()

    st.title("CI/CD Simulator Dashboard")
    st.caption("Local workshop project built with Python and Streamlit.")

    left_column, right_column = st.columns([2, 3])

    with left_column:
        st.subheader("Create Build Job")
        with st.form("create_job_form"):
            job_name = st.text_input("Job name", value="Build frontend")
            branch_name = st.text_input("Branch", value="main")
            create_job_submitted = st.form_submit_button("Add job to queue")

        if create_job_submitted:
            simulator.create_job(job_name, branch_name)
            st.success("The job was added to the queue.")

        st.subheader("Job Processing")
        if st.button("Process next job", use_container_width=True):
            completed_job = simulator.process_next_job()
            if completed_job is None:
                st.info("No job was processed.")
            else:
                st.success(
                    f"Job #{completed_job.job_id} completed on {completed_job.assigned_agent}."
                )

        st.subheader("Deployment Control")
        new_version = st.text_input("Version to deploy", value="v1.0.1")
        deploy_clicked = st.button("Deploy new version", use_container_width=True)
        rollback_clicked = st.button("Emergency rollback", use_container_width=True)

        if deploy_clicked:
            if simulator.deploy_version(new_version):
                st.success(f"Version {new_version.strip()} deployed.")
            else:
                st.warning("Enter a valid version before deploying.")

        if rollback_clicked:
            restored_version = simulator.emergency_rollback()
            if restored_version is None:
                st.warning("Rollback is not possible yet.")
            else:
                st.success(f"Rollback completed. Current version: {restored_version}")

    with right_column:
        st.subheader("System Status")
        metric_a, metric_b, metric_c, metric_d = st.columns(4)
        metric_a.metric("Queued jobs", len(simulator.job_queue))
        metric_b.metric("Completed jobs", len(simulator.completed_jobs))
        metric_c.metric("Current version", simulator.get_current_version())
        metric_d.metric("Log entries", len(simulator.logs))

        st.subheader("Execution Agents")
        st.table(simulator.get_agent_status())

        st.subheader("Pipeline Stage Flow")
        render_pipeline(simulator.get_pipeline_stages())

        st.subheader("Queued Jobs")
        queued_jobs = [
            {
                "Job ID": job.job_id,
                "Name": job.name,
                "Branch": job.branch,
                "Status": job.status,
            }
            for job in simulator.job_queue
        ]
        if queued_jobs:
            st.table(queued_jobs)
        else:
            st.info("There are no queued jobs.")

        st.subheader("Completed Jobs")
        completed_jobs = [
            {
                "Job ID": job.job_id,
                "Name": job.name,
                "Branch": job.branch,
                "Agent": job.assigned_agent,
                "Status": job.status,
            }
            for job in simulator.completed_jobs
        ]
        if completed_jobs:
            st.table(completed_jobs)
        else:
            st.info("No jobs have completed yet.")

        st.subheader("Console Logs")
        search_term = st.text_input("Search logs", value="")
        if search_term.strip():
            filtered_logs = [
                entry
                for entry in simulator.logs
                if search_term.lower() in entry.lower()
            ]
        else:
            filtered_logs = simulator.logs

        if filtered_logs:
            st.text_area(
                "Real-time log viewer",
                value="\n".join(filtered_logs),
                height=320,
            )
        else:
            st.info("No logs match the current filter.")


if __name__ == "__main__":
    main()
