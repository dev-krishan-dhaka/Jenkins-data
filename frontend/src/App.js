import { useEffect, useState } from "react";

import {
  FaFolder,
  FaFolderOpen,
  FaFileCode
} from "react-icons/fa";

function App() {

  const [pipelines, setPipelines] = useState([]);

  const [selectedPipeline, setSelectedPipeline] = useState(null);

  const [expandedFolders, setExpandedFolders] = useState({});

  const [showSummary, setShowSummary] = useState(true);

  // =====================================================
  // FETCH DATA
  // =====================================================

  useEffect(() => {

    fetch("http://127.0.0.1:5000/pipelines")

      .then((res) => res.json())

      .then((data) => {

        setPipelines(data);

      });

  }, []);

  // =====================================================
  // TABLE STYLES
  // =====================================================

  const tableHeader = {

    border: "1px solid #ddd",

    padding: "12px",

    textAlign: "left",

    backgroundColor: "#f1f5f9"
  };

  const tableCell = {

    border: "1px solid #ddd",

    padding: "12px"
  };

  // =====================================================
  // BUILD TREE
  // =====================================================

  const buildTree = (pipelines) => {

    const tree = {};

    pipelines.forEach((pipeline) => {

      const parts = pipeline.name.split("/");

      let current = tree;

      parts.forEach((part, index) => {

        // LAST PART = PIPELINE
        if (index === parts.length - 1) {

          current[part] = pipeline;

        }

        // FOLDER
        else {

          if (!current[part]) {

            current[part] = {};

          }

          current = current[part];

        }

      });

    });

    return tree;

  };

  const treeData = buildTree(pipelines);

  // =====================================================
  // TOGGLE FOLDER
  // =====================================================

  const toggleFolder = (folderName) => {

    setExpandedFolders((prev) => ({

      ...prev,

      [folderName]: !prev[folderName]

    }));

  };

  // =====================================================
  // RENDER TREE
  // =====================================================

  const renderTree = (

    node,

    parentPath = ""

  ) => {

    return Object.keys(node).map((key) => {

      const value = node[key];

      const currentPath = (
        parentPath
          ? `${parentPath}/${key}`
          : key
      );

      // ============================================
      // PIPELINE
      // ============================================

      if (value.type) {

        const isSelected = (

          selectedPipeline?.name
          === value.name

        );

        return (

          <div
            key={currentPath}
            onClick={() => {

              setSelectedPipeline(value);

              setShowSummary(false);

            }}
            style={{
              display: "flex",
              alignItems: "center",
              gap: "8px",
              padding: "10px",
              marginLeft: "20px",
              cursor: "pointer",
              borderRadius: "8px",
              backgroundColor:
                isSelected
                  ? "#dbeafe"
                  : "transparent",
              transition: "0.2s"
            }}
          >

            <FaFileCode color="#2563eb" />

            <span>
              {key}
            </span>

          </div>

        );

      }

      // ============================================
      // FOLDER
      // ============================================

      const isExpanded =
        expandedFolders[currentPath];

      return (

        <div key={currentPath}>

          <div
            onClick={() => {

              toggleFolder(currentPath);

            }}
            style={{
              display: "flex",
              alignItems: "center",
              gap: "8px",
              padding: "10px",
              cursor: "pointer",
              fontWeight: "bold",
              borderRadius: "8px",
              transition: "0.2s"
            }}
          >

            {

              isExpanded

                ? <FaFolderOpen color="#eab308" />

                : <FaFolder color="#eab308" />

            }

            <span>
              {key}
            </span>

          </div>

          {

            isExpanded && (

              <div
                style={{
                  marginLeft: "15px"
                }}
              >

                {renderTree(
                  value,
                  currentPath
                )}

              </div>

            )

          }

        </div>

      );

    });

  };

  // =====================================================
  // UI
  // =====================================================

  return (

    <div
      style={{
        display: "flex",
        height: "100vh",
        fontFamily: "Arial"
      }}
    >

      {/* LEFT PANEL */}

      <div
        style={{
          width: "30%",
          borderRight: "1px solid #ddd",
          padding: "20px",
          overflowY: "auto",
          backgroundColor: "#f8fafc"
        }}
      >

        <h2>
          Jenkins Explorer
        </h2>

        {/* SUMMARY BUTTON */}

        <div
          onClick={() => {

            setShowSummary(true);

            setSelectedPipeline(null);

          }}
          style={{
            display: "flex",
            alignItems: "center",
            gap: "8px",
            padding: "10px",
            marginTop: "20px",
            cursor: "pointer",
            borderRadius: "8px",
            backgroundColor:
              showSummary
                ? "#dbeafe"
                : "transparent",
            fontWeight: "bold"
          }}
        >

          📊 Summary

        </div>

        {/* TREE */}

        <div
          style={{
            marginTop: "20px"
          }}
        >

          {renderTree(treeData)}

        </div>

      </div>

      {/* RIGHT PANEL */}

      <div
        style={{
          width: "70%",
          padding: "30px",
          backgroundColor: "#ffffff",
          overflowY: "auto"
        }}
      >

        {

          // =================================================
          // SUMMARY PAGE
          // =================================================

          showSummary ? (

            <div>

              <h1>
                Pipelines Summary
              </h1>

              <table
                style={{
                  width: "100%",
                  borderCollapse: "collapse",
                  marginTop: "20px"
                }}
              >

                <thead>

                  <tr>

                    <th style={tableHeader}>
                      Pipeline
                    </th>

                    <th style={tableHeader}>
                      Type
                    </th>

                    <th style={tableHeader}>
                      Repository
                    </th>

                    <th style={tableHeader}>
                      Branch
                    </th>

                  </tr>

                </thead>

                <tbody>

                  {

                    pipelines.map((pipeline) => (

                      <tr
                        key={pipeline.name}
                        style={{
                          cursor: "pointer"
                        }}
                        onClick={() => {

                          setSelectedPipeline(
                            pipeline
                          );

                          setShowSummary(false);

                        }}
                      >

                        <td style={tableCell}>
                          {pipeline.name}
                        </td>

                        <td style={tableCell}>
                          {pipeline.type}
                        </td>

                        <td style={tableCell}>

                          {

                            pipeline.repo_url
                              || "-"

                          }

                        </td>

                        <td style={tableCell}>

                          {

                            pipeline.branch
                              || "-"

                          }

                        </td>

                      </tr>

                    ))

                  }

                </tbody>

              </table>

            </div>

          )

          // =================================================
          // PIPELINE DETAILS PAGE
          // =================================================

          : selectedPipeline ? (

            <div>

              <h1>
                Pipeline Details
              </h1>

              <div
                style={{
                  marginTop: "20px",
                  padding: "25px",
                  border: "1px solid #ddd",
                  borderRadius: "12px",
                  backgroundColor: "#f9fafb",
                  maxWidth: "700px"
                }}
              >

                <h2>
                  {selectedPipeline.name}
                </h2>

                <hr />

                <p>

                  <strong>Type:</strong>{" "}

                  {selectedPipeline.type}

                </p>

                {

                  selectedPipeline.is_scm && (

                    <>

                      <p>

                        <strong>Repository:</strong>{" "}

                        {selectedPipeline.repo_url}

                      </p>

                      <p>

                        <strong>Branch:</strong>{" "}

                        {selectedPipeline.branch}

                      </p>

                    </>

                  )

                }

                <p>

                  <strong>Job URL:</strong>{" "}

                  <a
                    href={selectedPipeline.job_url}
                    target="_blank"
                    rel="noreferrer"
                  >

                    Open Pipeline

                  </a>

                </p>

              </div>

            </div>

          )

          // =================================================
          // EMPTY STATE
          // =================================================

          : (

            <p>
              Select a pipeline
            </p>

          )

        }

      </div>

    </div>

  );

}

export default App;
