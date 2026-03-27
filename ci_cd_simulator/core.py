from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque, List, Optional


@dataclass
class Agent:
    name: str
    status: str = "Free"
    current_job: Optional["Job"] = None


@dataclass
class Job:
    id: int
    name: str
    branch: str
    status: str = "Queued"


class StageNode:
    def __init__(self, name: str) -> None:
        self.name = name
        self.next: Optional["StageNode"] = None


class PipelineStages:
    def __init__(self) -> None:
        self.head: Optional[StageNode] = None

    def append_stage(self, stage_name: str) -> None:
        new_node = StageNode(stage_name)
        if self.head is None:
            self.head = new_node
            return

        current = self.head
        while current.next is not None:
            current = current.next
        current.next = new_node

    def traverse(self) -> List[str]:
        stages: List[str] = []
        current = self.head
        while current is not None:
            stages.append(current.name)
            current = current.next
        return stages


class CICDSimulator:
    def __init__(self) -> None:
        self.agents: List[Agent] = [
            Agent("Ubuntu"),
            Agent("Windows"),
            Agent("macOS"),
            Agent("Alpine"),
        ]
        self.job_queue: Deque[Job] = deque()
        self.deployed_versions: List[str] = []
        self.logs: List[str] = []
        self.next_job_id: int = 1
        self.pipeline_stages = self._build_pipeline_stages()
        self.add_log("CI/CD simulator initialized.")

    def _build_pipeline_stages(self) -> PipelineStages:
        pipeline_stages = PipelineStages()
        for stage_name in [
            "Checkout",
            "Install Dependencies",
            "Linter",
            "Unit Tests",
            "Deployment",
        ]:
            pipeline_stages.append_stage(stage_name)
        return pipeline_stages

    def create_job(self, name: str, branch: str) -> Job:
        job = Job(id=self.next_job_id, name=name, branch=branch)
        self.next_job_id += 1
        self.enqueue_job(job)
        return job

    def enqueue_job(self, job: Job) -> None:
        job.status = "Queued"
        self.job_queue.append(job)
        self.add_log(
            f"Job #{job.id} '{job.name}' from branch '{job.branch}' entered the queue."
        )

    def assign_job_to_free_agent(self) -> Optional[tuple[Agent, Job]]:
        if not self.job_queue:
            self.add_log("No jobs are waiting in the queue.")
            return None

        for agent in self.agents:
            if agent.status == "Free":
                job = self.job_queue.popleft()
                agent.status = "Busy"
                agent.current_job = job
                job.status = "Running"
                self.add_log(f"Job #{job.id} was assigned to agent {agent.name}.")
                return agent, job

        self.add_log("No free agents are available. The next job remains queued.")
        return None

    def process_next_job(self) -> Optional[Job]:
        assignment = self.assign_job_to_free_agent()
        if assignment is None:
            return None

        agent, job = assignment
        for stage_name in self.pipeline_stages.traverse():
            self.add_log(f"Job #{job.id}: stage '{stage_name}' completed.")

        job.status = "Completed"
        self.add_log(f"Job #{job.id} finished successfully on agent {agent.name}.")
        agent.current_job = None
        agent.status = "Free"
        self.add_log(f"Agent {agent.name} is now free.")
        return job

    def deploy_version(self, version: str) -> bool:
        cleaned_version = version.strip()
        if not cleaned_version:
            self.add_log("Deployment skipped because the version is empty.")
            return False

        self.deployed_versions.append(cleaned_version)
        self.add_log(f"Version {cleaned_version} was deployed.")
        return True

    def rollback(self) -> Optional[str]:
        if len(self.deployed_versions) < 2:
            self.add_log("Rollback skipped because there is no previous version to restore.")
            return None

        removed_version = self.deployed_versions.pop()
        restored_version = self.deployed_versions[-1]
        self.add_log(
            f"Rollback executed. Removed version {removed_version} and restored version {restored_version}."
        )
        return restored_version

    def add_log(self, message: str) -> None:
        self.logs.append(message)

    def get_logs(self, filter_text: Optional[str] = None) -> List[str]:
        if not filter_text:
            return self.logs.copy()

        normalized_filter = filter_text.lower()
        return [log for log in self.logs if normalized_filter in log.lower()]

    def get_agents_status(self) -> List[dict]:
        return [
            {
                "name": agent.name,
                "status": agent.status,
                "current_job": agent.current_job.name if agent.current_job else None,
            }
            for agent in self.agents
        ]

    def get_queue_status(self) -> List[dict]:
        return [
            {
                "id": job.id,
                "name": job.name,
                "branch": job.branch,
                "status": job.status,
            }
            for job in self.job_queue
        ]

    def get_versions_stack(self) -> List[str]:
        return self.deployed_versions.copy()

    def get_pipeline_stages(self) -> List[str]:
        return self.pipeline_stages.traverse()
