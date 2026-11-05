# DevOps Practice Labs

![Bash](https://img.shields.io/badge/Bash-Scripting-4EAA25?logo=gnubash&logoColor=white) ![Python](https://img.shields.io/badge/Python-Automation-3776AB?logo=python&logoColor=white)

A collection of DevOps training exercises in Bash and Python. Each folder contains its own task brief and implementation files. The exercises cover text processing, data conversion, templating, a small Flask app, and system monitoring.

| Exercise | Focus |
| --- | --- |
| [Account CSV cleanup](epm-devops-essentials-bash-tasks-task1/) | Bash script for consistent names and email addresses |
| [Test output to JSON](epm-devops-essentials-bash-tasks-task2/) | Parse text test results into structured JSON |
| [`sed` and `awk` practice](epm-devops-lab-bash-tasks-task_sedawk/) | Transform passwd-style records |
| [Apache config generator](epm-practice-lab-python-tasks-apache-config/) | Render virtual-host configuration from YAML with Jinja2 |
| [Archive cleanup](epm-practice-lab-python-tasks-clean-archive/) | Clean and repack a ZIP archive with Python |
| [Flask pull request viewer](epm-practice-lab-python-tasks-flask-app/) | Display GitHub pull requests in a Flask interface |
| [System snapshot utility](epm-practice-lab-python-tasks-snapshot-util/) | Record system metrics using `psutil` |

## How to explore

Open a folder's `README.md` for its original task specification, then inspect the neighboring script and configuration files. Dependency and run instructions vary by exercise; the Python labs include individual `requirements.txt` files where needed.

> These are learning exercises, not deployed production services.
