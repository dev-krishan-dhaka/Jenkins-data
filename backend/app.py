from flask import Flask, jsonify
from flask_cors import CORS

from jenkins_service import (
    get_jenkins_session,
    fetch_all_pipelines
)

app = Flask(__name__)

CORS(app)

# =============================================================================
# JENKINS CONFIG
# =============================================================================

JENKINS_URL = "http://localhost:8080"

JENKINS_USERNAME = "dev"

JENKINS_API_TOKEN = "11726fb1e52f5e6577dde5150f517782ca"


# =============================================================================
# CREATE JENKINS SESSION
# =============================================================================

get_jenkins_session(

    JENKINS_USERNAME,

    JENKINS_API_TOKEN
)


# =============================================================================
# GET ALL PIPELINES
# =============================================================================

@app.route("/pipelines")

def pipelines():

    data = fetch_all_pipelines(
        JENKINS_URL
    )

    return jsonify(data)


# =============================================================================
# RUN APP
# =============================================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )
