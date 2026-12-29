
pipeline {
    agent any

    environment {
        IMAGE_NAME = 'sfarwah/campushub'
        AZURE_APP = 'campushub-webapp'
        AZURE_RG = 'campushub-rg'
        IMAGE_TAG = "jenkins-${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                sh 'docker build -t $IMAGE_NAME:$IMAGE_TAG .'
            }
        }

        stage('Automated Testing') {
            steps {
                sh 'docker run --rm $IMAGE_NAME:$IMAGE_TAG python -m unittest test_app -v'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    sh '''
                        set +x
                        echo "$DOCKER_TOKEN" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push $IMAGE_NAME:$IMAGE_TAG
                    '''
                }
            }
        }

        stage('Deploy to Azure') {
            steps {
                withCredentials([
                    string(credentialsId: 'azure-client-id', variable: 'AZURE_CLIENT_ID'),
                    string(credentialsId: 'azure-client-secret', variable: 'AZURE_CLIENT_SECRET'),
                    string(credentialsId: 'azure-tenant-id', variable: 'AZURE_TENANT_ID')
                ]) {
                    sh '''
                        set +x
                        docker run --rm \
                          -e AZURE_CLIENT_ID \
                          -e AZURE_CLIENT_SECRET \
                          -e AZURE_TENANT_ID \
                          -e AZURE_APP \
                          -e AZURE_RG \
                          -e IMAGE_NAME \
                          -e IMAGE_TAG \
                          --entrypoint /bin/sh \
                          mcr.microsoft.com/azure-cli:latest -c '
                            set -e

                            az login --service-principal \
                              --username "$AZURE_CLIENT_ID" \
                              --password "$AZURE_CLIENT_SECRET" \
                              --tenant "$AZURE_TENANT_ID" \
                              --output none

                            az webapp sitecontainers update \
                              --name "$AZURE_APP" \
                              --resource-group "$AZURE_RG" \
                              --container-name main \
                              --image "index.docker.io/$IMAGE_NAME:$IMAGE_TAG" \
                              --target-port 5000

                            az webapp restart \
                              --name "$AZURE_APP" \
                              --resource-group "$AZURE_RG"
                          '
                    '''
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                withCredentials([
                    string(credentialsId: 'azure-client-id', variable: 'AZURE_CLIENT_ID'),
                    string(credentialsId: 'azure-client-secret', variable: 'AZURE_CLIENT_SECRET'),
                    string(credentialsId: 'azure-tenant-id', variable: 'AZURE_TENANT_ID')
                ]) {
                    sh '''
                        set +x
                        docker run --rm \
                          -e AZURE_CLIENT_ID \
                          -e AZURE_CLIENT_SECRET \
                          -e AZURE_TENANT_ID \
                          -e AZURE_APP \
                          -e AZURE_RG \
                          --entrypoint /bin/sh \
                          mcr.microsoft.com/azure-cli:latest -c '
                            set -e
                            az login --service-principal \
                              -u "$AZURE_CLIENT_ID" \
                              -p "$AZURE_CLIENT_SECRET" \
                              --tenant "$AZURE_TENANT_ID" \
                              --output none

                            HOST=$(az webapp show \
                              -n "$AZURE_APP" \
                              -g "$AZURE_RG" \
                              --query defaultHostName -o tsv)

                            curl --fail --retry 20 \
                              --retry-all-errors \
                              --retry-delay 15 \
                              "https://$HOST/health"
                          '
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'CampusHub successfully deployed to Azure!'
        }
        failure {
            echo 'Pipeline failed. Check console output.'
        }
        always {
            sh 'docker logout'
        }
    }
}
