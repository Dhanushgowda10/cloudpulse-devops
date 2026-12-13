
pipeline {
    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        timestamps()
    }

    environment {
        IMAGE_NAME = 'dhanushgowda10/cloudpulse'
        CONTAINER_NAME = 'cloudpulse'
        IMAGE_TAG = "${BUILD_NUMBER}"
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

        stage('Deploy Container') {
            steps {
                sh '''
                    docker rm -f $CONTAINER_NAME || true

                    docker run -d \
                    --name $CONTAINER_NAME \
                    -p 5000:5000 \
                    $IMAGE_NAME:$IMAGE_TAG
                '''
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    curl --fail --retry 10 \
                    --retry-delay 2 --retry-connrefused \
                    http://localhost:5000/health
                '''
            }
        }
    }

    post {
        success {
            echo 'CloudPulse deployment successful!'
        }

        failure {
            echo 'Pipeline failed. Check the console logs.'
        }

        always {
            echo 'Pipeline execution completed.'
        }
    }
}
