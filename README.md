# Assignment Submission Portal – Jenkins CI (DevOps Assignment 3)

**Student:** Abeera  **Registration No.:** FA23-BSE-012  **Course:** CSC418 DevOps for Cloud Computing

A Flask portal that accepts student name, registration number, assignment title and submission URL,
validates them, saves valid submissions and lists saved submissions. CI is done with a Jenkins
Controller + Agent running in Docker.

## Project structure

```
app/                  Flask application (main.py, validation.py, storage.py, templates/)
tests/                Automated tests (pytest)
scripts/              generate_report.py (JUnit XML -> JSON), send_report.py (POST to receiver)
report_receiver/      Local Flask report receiver (runs on the host, port 5001)
jenkins/              docker-compose.yml + Dockerfile.agent for Controller and Agent
Jenkinsfile           Pipeline definition
requirements.txt      Python dependencies
```

## 1. Run the application locally

```bash
python -m venv venv
venv\Scripts\activate            # Linux: source venv/bin/activate
pip install -r requirements.txt
python -m app.main               # open http://localhost:5000
python -m pytest -v              # run the tests
```

## 2. Start the local report receiver (on the host, outside Docker)

```bash
pip install flask
python report_receiver/receiver.py   # listens on 0.0.0.0:5001, endpoint POST /report
```
Received reports are saved in `report_receiver/received_reports/` (`latest-report.json` is always the newest).

## 3. Start Jenkins Controller and Agent (Docker Desktop, WSL 2)

| Component | Name |
|---|---|
| Controller container | fa23-bse-012-jenkins-controller |
| Agent container | fa23-bse-012-jenkins-agent |
| Agent node name / label | fa23-bse-012-linux |
| Pipeline job | fa23-bse-012-assignment-pipeline |
| Controller volume | fa23-bse-012-jenkins-home |
| Agent workspace volume | fa23-bse-012-agent-workspace |
| Docker network | fa23-bse-012-jenkins-network |

```bash
cd jenkins
docker compose up -d controller
docker exec fa23-bse-012-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword
```

1. Open http://localhost:8080, unlock Jenkins, install suggested plugins, create admin user.
2. **Manage Jenkins → Nodes → Built-In Node → Configure** → Number of executors = **0**.
3. **Manage Jenkins → Nodes → New Node** → name `fa23-bse-012-linux`, Permanent Agent:
   - Executors: 1, Remote root directory: `/home/jenkins/agent`
   - Labels: `fa23-bse-012-linux`, Usage: only build jobs with label expressions matching this node
   - Launch method: *Launch agent by connecting it to the controller*
4. Copy the secret shown on the node page into `jenkins/.env` (see `.env.example`), then:
   ```bash
   docker compose up -d --build agent
   ```
   The node should show as connected.

## 4. Create the pipeline job

New Item → `fa23-bse-012-assignment-pipeline` → Pipeline →
Definition: *Pipeline script from SCM* → Git → repository URL, branch `*/main`, Script Path `Jenkinsfile`.
Run **Build Now** once so Jenkins registers the `pollSCM` trigger. After that every push to GitHub is
built automatically within ~2 minutes.

## 5. Pipeline stages

Checkout → Environment Check → Install Dependencies → Test → Generate Report → Archive Artifacts → Send Report.
A failing test marks the build **FAILED**, but the report is still generated, archived and sent to
`http://host.docker.internal:5001/report`.

## 6. Useful commands

```bash
docker ps                                            # both containers running
docker stats fa23-bse-012-jenkins-controller fa23-bse-012-jenkins-agent
docker stop fa23-bse-012-jenkins-agent              # build waits in queue
docker start fa23-bse-012-jenkins-agent             # queued build runs
docker exec fa23-bse-012-jenkins-agent ls /home/jenkins/agent/workspace/fa23-bse-012-assignment-pipeline
```
