pipeline {
    // Run only on the Jenkins Agent (Controller has 0 executors)
    agent { label 'fa23-bse-012-linux' }

    // Automatic trigger: poll GitHub every 2 minutes for new commits
    triggers { pollSCM('H/2 * * * *') }

    options {
        buildDiscarder(logRotator(numToKeepStr: '30', artifactNumToKeepStr: '30'))
        disableConcurrentBuilds()
    }

    environment {
        REPORT_URL  = 'http://host.docker.internal:5001/report'
        REPORT_DIR  = 'reports'
        REPORT_JSON = 'reports/test-report.json'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty=format:"Commit: %H%nAuthor: %an%nMessage: %s"'
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job Name     : ${env.JOB_NAME}"
                echo "Build Number : ${env.BUILD_NUMBER}"
                echo "Agent Name   : ${env.NODE_NAME}"
                echo "Workspace    : ${env.WORKSPACE}"
                sh 'hostname && python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                // A failing test marks the build FAILED but lets the next stages run
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        mkdir -p ${REPORT_DIR}
                        . venv/bin/activate
                        python -m pytest -v --junitxml=${REPORT_DIR}/junit.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . venv/bin/activate || true
                    python3 scripts/generate_report.py ${REPORT_DIR}/junit.xml ${REPORT_JSON}
                    cat ${REPORT_JSON}
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                junit allowEmptyResults: true, testResults: 'reports/junit.xml'
                archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh 'python3 scripts/send_report.py ${REPORT_JSON} ${REPORT_URL}'
            }
        }
    }

    post {
        // Safety net: if an earlier stage crashed, still create, archive and send a report
        unsuccessful {
            script {
                if (!fileExists(env.REPORT_JSON)) {
                    sh 'python3 scripts/generate_report.py ${REPORT_DIR}/junit.xml ${REPORT_JSON} || true'
                    archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
                    sh 'python3 scripts/send_report.py ${REPORT_JSON} ${REPORT_URL} || true'
                }
            }
        }
        always {
            echo "Build ${env.BUILD_NUMBER} finished with status: ${currentBuild.currentResult}"
        }
    }
}
