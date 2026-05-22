import requests
import urllib3
from requests.auth import HTTPBasicAuth
import xml.etree.ElementTree as ET
import re
import time

# =============================================================================
# DISABLE SSL WARNINGS
# =============================================================================

urllib3.disable_warnings(
    urllib3.exceptions.InsecureRequestWarning
)

# =============================================================================
# GLOBAL SESSION
# =============================================================================

session = None


# =============================================================================
# BUILD JENKINS JOB URL
# =============================================================================

def build_job_url(
    jenkins_url,
    job_name
):

    parts = job_name.split('/')

    job_path = ""

    for part in parts:

        job_path += f"/job/{part}"

    return (
        f"{jenkins_url.rstrip('/')}"
        f"{job_path}"
    )


# =============================================================================
# CREATE JENKINS SESSION
# =============================================================================

def get_jenkins_session(
    username,
    api_token
):

    global session

    session = requests.Session()

    session.auth = HTTPBasicAuth(
        username,
        api_token
    )

    session.verify = False

    return session


# =============================================================================
# GET JENKINS CRUMB
# =============================================================================

def get_crumb(
    jenkins_url
):

    try:

        crumb_url = (
            f"{jenkins_url.rstrip('/')}"
            f"/crumbIssuer/api/json"
        )

        response = session.get(
            crumb_url
        )

        if response.status_code == 200:

            return response.json()

        return None

    except:

        return None


# =============================================================================
# EXTRACT JOBS RECURSIVELY
# =============================================================================

def extract_jobs_recursive(
    jobs,
    parent=""
):

    result = []

    for job in jobs:

        current_name = (
            f"{parent}/{job['name']}"
            if parent
            else job['name']
        )

        # Folder support
        if "_class" in job and (

            "Folder" in job["_class"]
            or "folder" in job["_class"].lower()

        ):

            folder_url = (
                job["url"].rstrip("/")
                + "/api/json?tree=jobs[name,url,_class]"
            )

            try:

                response = session.get(
                    folder_url
                )

                folder_jobs = response.json().get(
                    "jobs",
                    []
                )

                result.extend(

                    extract_jobs_recursive(

                        folder_jobs,

                        current_name
                    )
                )

            except Exception as e:

                print(
                    f"❌ Folder Error: {e}"
                )

        else:

            result.append(current_name)

    return result


# =============================================================================
# FETCH EMBEDDED PIPELINE SCRIPT
# =============================================================================

def fetch_embedded_pipeline_script(
    jenkins_url,
    job_name
):

    try:

        groovy_script = f"""
import jenkins.model.*
import org.jenkinsci.plugins.workflow.job.*
import org.jenkinsci.plugins.workflow.cps.*

def job = Jenkins.instance.getItemByFullName("{job_name}")

if (job == null) {{
    println("JOB_NOT_FOUND")
    return
}}

def definition = job.getDefinition()

if (definition instanceof CpsFlowDefinition) {{

    println(definition.getScript())

}} else {{

    println("NOT_EMBEDDED_PIPELINE")
}}
"""

        script_url = (
            f"{jenkins_url.rstrip('/')}"
            f"/scriptText"
        )

        crumb = get_crumb(
            jenkins_url
        )

        headers = {}

        if crumb:

            headers[
                crumb['crumbRequestField']
            ] = crumb['crumb']

        response = session.post(

            script_url,

            data={
                "script": groovy_script
            },

            headers=headers,

            timeout=30
        )

        if response.status_code == 200:

            result = response.text.strip()

            if (
                result
                and "NOT_EMBEDDED_PIPELINE"
                not in result
            ):

                return result

        return None

    except Exception as e:

        print(
            f"❌ Embedded Pipeline Error: {e}"
        )

        return None


# =============================================================================
# FETCH JENKINSFILE FROM WORKSPACE
# =============================================================================

def fetch_jenkinsfile_from_workspace(
    jenkins_url,
    job_name,
    script_path="Jenkinsfile"
):

    try:

        base_job_url = build_job_url(
            jenkins_url,
            job_name
        )

        urls_to_try = [

            f"{base_job_url}/ws/{script_path}",

            f"{base_job_url}/lastBuild/ws/{script_path}",

            f"{base_job_url}/execution/node/3/ws/{script_path}",

            f"{base_job_url}/lastBuild/execution/node/3/ws/{script_path}"
        ]

        for workspace_url in urls_to_try:

            response = session.get(
                workspace_url,
                timeout=20
            )

            if response.status_code == 200:

                text = response.text

                if (
                    "pipeline {" in text
                    or "node {" in text
                ):

                    return text

        return None

    except Exception as e:

        print(
            f"❌ Workspace Error: {e}"
        )

        return None


# =============================================================================
# FETCH JENKINSFILE VIA HELPER JOB
# =============================================================================

def fetch_jenkinsfile_via_helper_job(
    jenkins_url,
    scm_info
):

    try:

        repo_url = scm_info.get(
            "Repository URL"
        )

        branch = scm_info.get(
            "Branch",
            "main"
        )

        script_path = scm_info.get(
            "Jenkinsfile Path",
            "Jenkinsfile"
        )

        credentials_id = scm_info.get(
            "Credentials ID",
            ""
        )

        helper_job_name = (
            "temp-jenkinsfile-export"
        )

        helper_config_xml = f"""
<?xml version='1.1' encoding='UTF-8'?>
<project>

  <actions/>

  <description>
Temporary Jenkins helper job
  </description>

  <keepDependencies>false</keepDependencies>

  <properties/>

  <scm class="hudson.plugins.git.GitSCM">

    <configVersion>2</configVersion>

    <userRemoteConfigs>

      <hudson.plugins.git.UserRemoteConfig>

        <url>{repo_url}</url>

        <credentialsId>
            {credentials_id}
        </credentialsId>

      </hudson.plugins.git.UserRemoteConfig>

    </userRemoteConfigs>

    <branches>

      <hudson.plugins.git.BranchSpec>

        <name>{branch}</name>

      </hudson.plugins.git.BranchSpec>

    </branches>

    <doGenerateSubmoduleConfigurations>
        false
    </doGenerateSubmoduleConfigurations>

    <submoduleCfg class="empty-list"/>

    <extensions/>

  </scm>

  <canRoam>true</canRoam>

  <disabled>false</disabled>

  <builders>

    <hudson.tasks.Shell>

      <command>
cp {script_path} exported-Jenkinsfile
      </command>

    </hudson.tasks.Shell>

  </builders>

  <publishers>

    <hudson.tasks.ArtifactArchiver>

      <artifacts>
exported-Jenkinsfile
      </artifacts>

      <allowEmptyArchive>false</allowEmptyArchive>

    </hudson.tasks.ArtifactArchiver>

  </publishers>

  <buildWrappers/>

</project>
"""

        crumb = get_crumb(
            jenkins_url
        )

        headers = {
            "Content-Type":
            "application/xml"
        }

        if crumb:

            headers[
                crumb['crumbRequestField']
            ] = crumb['crumb']

        # DELETE OLD HELPER JOB
        delete_url = (
            f"{jenkins_url.rstrip('/')}"
            f"/job/{helper_job_name}/doDelete"
        )

        session.post(
            delete_url,
            headers=headers
        )

        # CREATE NEW JOB
        create_url = (
            f"{jenkins_url.rstrip('/')}"
            f"/createItem?name="
            f"{helper_job_name}"
        )

        create_response = session.post(

            create_url,

            data=helper_config_xml.encode(
                "utf-8"
            ),

            headers=headers
        )

        if create_response.status_code not in [
            200,
            201
        ]:

            return None

        # BUILD JOB
        build_url = (
            f"{jenkins_url.rstrip('/')}"
            f"/job/{helper_job_name}/build"
        )

        session.post(
            build_url,
            headers=headers
        )

        time.sleep(10)

        # DOWNLOAD ARTIFACT
        artifact_url = (
            f"{jenkins_url.rstrip('/')}"
            f"/job/{helper_job_name}/lastBuild/"
            f"artifact/exported-Jenkinsfile"
        )

        artifact_response = session.get(
            artifact_url
        )

        if artifact_response.status_code == 200:

            return artifact_response.text

        return None

    except Exception as e:

        print(
            f"❌ Helper Job Error: {e}"
        )

        return None


# =============================================================================
# EXTRACT SCM INFO
# =============================================================================

def extract_scm_info(
    xml_string
):

    try:

        root = ET.fromstring(
            xml_string
        )

        scm_def = root.find(
            './/definition[@class="org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition"]'
        )

        if scm_def is not None:

            scm = scm_def.find('scm')

            if scm is not None:

                info = {}

                git_url = scm.find('.//url')

                if git_url is not None and git_url.text:

                    info['repo_url'] = (
                        git_url.text
                    )

                branch = scm.find('.//name')

                if branch is not None and branch.text:

                    info['branch'] = (
                        branch.text
                    )

                script_path = scm_def.find(
                    'scriptPath'
                )

                if (
                    script_path is not None
                    and script_path.text
                ):

                    info['script_path'] = (
                        script_path.text
                    )

                credentials = scm.find(
                    './/credentialsId'
                )

                if (
                    credentials is not None
                    and credentials.text
                ):

                    info['credentials_id'] = (
                        credentials.text
                    )

                return info

        return None

    except:

        return None


# =============================================================================
# EXTRACT TRIGGERS
# =============================================================================

def extract_triggers(
    xml_string
):

    triggers = []

    try:

        root = ET.fromstring(
            xml_string
        )

        scm_trigger = root.find(
            './/hudson.triggers.SCMTrigger'
        )

        if scm_trigger is not None:

            spec = scm_trigger.find(
                'spec'
            )

            if spec is not None and spec.text:

                triggers.append(
                    spec.text
                )

        return triggers

    except:

        return []


# =============================================================================
# DETERMINE JOB TYPE
# =============================================================================

def get_job_type(
    xml_string
):

    if "CpsScmFlowDefinition" in xml_string:

        return "SCM Pipeline"

    elif "CpsFlowDefinition" in xml_string:

        return "Embedded Pipeline"

    else:

        return "Other"


# =============================================================================
# FETCH ALL PIPELINES
# =============================================================================

def fetch_all_pipelines(
    jenkins_url
):

    all_pipelines = []

    api_url = (
        f"{jenkins_url.rstrip('/')}"
        f"/api/json?tree=jobs[name,url,_class]"
    )

    response = session.get(
        api_url
    )

    jobs = response.json().get(
        'jobs',
        []
    )

    job_list = extract_jobs_recursive(
        jobs
    )

    for job_name in job_list:

        try:

            base_job_url = build_job_url(
                jenkins_url,
                job_name
            )

            config_url = (
                f"{base_job_url}/config.xml"
            )

            config_response = session.get(
                config_url
            )

            if config_response.status_code != 200:

                continue

            raw_xml = config_response.text

            scm_info = extract_scm_info(
                raw_xml
            )

            pipeline_type = get_job_type(
                raw_xml
            )

            pipeline_data = {

                "name": job_name,

                "type": pipeline_type,

                "is_scm": (
                    pipeline_type
                    == "SCM Pipeline"
                ),

                "repo_url": (
                    scm_info.get("repo_url")
                    if scm_info
                    else None
                ),

                "branch": (
                    scm_info.get("branch")
                    if scm_info
                    else None
                ),

                "script_path": (
                    scm_info.get("script_path")
                    if scm_info
                    else None
                ),

                "credentials_id": (
                    scm_info.get("credentials_id")
                    if scm_info
                    else None
                ),

                "triggers": extract_triggers(
                    raw_xml
                ),

                "job_url": (
                    base_job_url + "/"
                )
            }

            all_pipelines.append(
                pipeline_data
            )

        except Exception as e:

            print(
                f"❌ Error processing "
                f"{job_name}: {e}"
            )

    return all_pipelines
