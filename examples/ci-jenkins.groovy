pipeline {
  agent any
  stages {
    stage('CsvGuard') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
