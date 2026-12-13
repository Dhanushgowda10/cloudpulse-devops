pipeline {
    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        timestamps()
    }

    environment {
        IMAGE_NAME = 'dhanushgowda10/cloudpulse'
        IMAGE_TAG = "${BUILD_NUMBER}"
        KUBECONFIG = '/var/lib/jenkins/.kube/config'
    }

    triggers {
        pollSCM('H/5 * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build -t $IMAGE_NAME:$IMAGE_TAG .
                '''
            }
        }

        stage('Automated Testing') {
            steps {
                sh '''
                    docker run --rm $IMAGE_NAME:$IMAGE_TAG \
                    python -m pytest -v -p no:cacheprovider
                '''
            }
        }

        stage('Validate Helm Chart') {
            steps {
                sh '''
                    helm lint ./helm/cloudpulse
                '''
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        export DOCKER_CONFIG=$(mktemp -d)
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT

                        echo "$DOCKER_TOKEN" | docker login \
                        -u "$DOCKER_USER" --password-stdin

                        docker push $IMAGE_NAME:$IMAGE_TAG

                        docker tag $IMAGE_NAME:$IMAGE_TAG \
                        $IMAGE_NAME:latest

                        docker push $IMAGE_NAME:latest

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    helm upgrade --install cloudpulse \
                    ./helm/cloudpulse \
                    --namespace cloudpulse \
                    --set-string image.tag=$IMAGE_TAG \
                    --rollback-on-failure \
                    --wait \
                    --timeout 5m
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    kubectl rollout status deployment/cloudpulse \
                    -n cloudpulse --timeout=120s

                    kubectl get pods -n cloudpulse
                    kubectl get svc -n cloudpulse

                    helm list -n cloudpulse
                '''
            }
        }
    }

    post {
        success {
            echo 'CloudPulse Kubernetes deployment successful!'
        }

        failure {
            echo 'Pipeline failed. Check deployment logs.'
        }

        always {
            echo 'Pipeline execution completed.'
        }
    }
}
