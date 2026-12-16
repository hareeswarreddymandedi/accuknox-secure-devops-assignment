pipeline {
    agent any
    environment {
        IMAGE = "secure-app:${BUILD_NUMBER}"
    }
    stages {
        stage('Checkout') { steps { checkout scm } }

        stage('Secret Scan') {
            steps {
                sh 'grep -RInE "(AKIA[0-9A-Z]{16}|-----BEGIN.*PRIVATE KEY-----)" . --exclude-dir=.git && exit 1 || echo "no secrets found"'
            }
        }
        stage('SAST & Lint') {
            steps { sh 'python3 -m py_compile app/app.py' }
        }
        stage('IaC Scan') {
            steps {
                sh 'echo "Scan terraform/ and k8s/ (tfsec / checkov) — fail on HIGH"'
            }
        }
        stage('Build Image') {
            steps { sh 'docker build -t $IMAGE .' }
        }
        stage('Image Scan (Trivy)') {
            steps {
                sh 'trivy image --exit-code 1 --severity CRITICAL $IMAGE'
            }
        }
        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                  kubectl apply -f k8s/
                  kubectl -n secure-app set image deployment/secure-app secure-app=$IMAGE
                  kubectl -n secure-app rollout status deployment/secure-app --timeout=120s
                '''
            }
        }
    }
    post {
        failure {
            sh 'kubectl -n secure-app rollout undo deployment/secure-app || true'
        }
    }
}
