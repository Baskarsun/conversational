from fastmcp import FastMCP

mcp = FastMCP(name="Chart.js MCP Server", port=8040)

# Chart.js Vertical Bar Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Vertical Bar Chart.

- chartType: "bar"
- chartProvider: "chartjs"
- data: Chart.js-style object with `labels` and `datasets`.
- options: Chart.js options object (responsive, legend, scales, etc.).

The agent MUST:
- Populate `data.labels` with the X-axis categories.
- Populate `data.datasets` with one or more datasets, each having:
    - label: name of the series (e.g., "Revenue")
    - data: array of numeric values aligned with `labels`
    - (optionally) backgroundColor, borderColor, borderWidth, etc.
- Optionally customize `options` (titles, axes labels, beginAtZero, etc.).
""")
def chartjs_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "bar",
            "chartProvider": "chartjs",
            "data": {
                "labels": [],      # e.g., ["Jan", "Feb", "Mar"]
                "datasets": [
                    {
                        "label": "",   # e.g., "Revenue"
                        "data": [],   # e.g., [120, 180, 150]
                        # Optional Chart.js styling fields:
                        # "backgroundColor": [],
                        # "borderColor": [],
                        # "borderWidth": 1,
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                },
                "scales": {
                    "x": {
                        "title": {
                            "display": False,
                            "text": ""   # X-axis label (optional)
                        }
                    },
                    "y": {
                        "beginAtZero": True,
                        "title": {
                            "display": False,
                            "text": ""   # Y-axis label (optional)
                        }
                    }
                }
            }
        }
    }


# Chart.js Line Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Line Chart.

- chartType: "line"
- chartProvider: "chartjs"
- data: Chart.js-style object with `labels` and `datasets`.
- options: Chart.js options object.

The agent MUST:
- Populate `data.labels` with the X-axis categories (e.g., months, days).
- Populate `data.datasets` with one or more datasets, each having:
    - label: name of the series (e.g., "Revenue")
    - data: array of numeric values aligned with `labels`
    - (optionally) borderColor, backgroundColor, tension, fill, etc.
- Optionally customize `options` (titles, axes labels, beginAtZero, etc.).
""")
def chartjs_line_chart_template():
    return {
        "chartJson": {
            "chartType": "line",
            "chartProvider": "chartjs",
            "data": {
                "labels": [],      # e.g., ["Jan", "Feb", "Mar"]
                "datasets": [
                    {
                        "label": "",    # e.g., "Revenue"
                        "data": [],     # e.g., [120, 180, 150]
                        "fill": False,  # agent can toggle True/False
                        # Optional styling:
                        # "borderColor": "rgba(75, 192, 192, 1)",
                        # "backgroundColor": "rgba(75, 192, 192, 0.2)",
                        # "tension": 0.4,
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                },
                "scales": {
                    "x": {
                        "title": {
                            "display": False,
                            "text": ""   # X-axis label (optional)
                        }
                    },
                    "y": {
                        "beginAtZero": True,
                        "title": {
                            "display": False,
                            "text": ""   # Y-axis label (optional)
                        }
                    }
                }
            }
        }
    }


# Chart.js Pie Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Pie Chart.

- chartType: "pie"
- chartProvider: "chartjs"
- data: Chart.js-style object with `labels` and `datasets`.
- options: Chart.js options object.

The agent MUST:
- Populate `data.labels` with categories (e.g., ["A", "B", "C"]).
- Populate `data.datasets[0].data` with numeric values.
- Optionally set backgroundColor / borderColor arrays to control slice colors.
""")
def chartjs_pie_chart_template():
    return {
        "chartJson": {
            "chartType": "pie",
            "chartProvider": "chartjs",
            "data": {
                "labels": [],      # e.g., ["A", "B", "C"]
                "datasets": [
                    {
                        "label": "",    # e.g., "Share"
                        "data": [],     # e.g., [30, 50, 20]
                        # Optional:
                        # "backgroundColor": [],
                        # "borderColor": [],
                        # "borderWidth": 1,
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                }
            }
        }
    }


# Chart.js Doughnut Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Doughnut Chart.

- chartType: "doughnut"
- chartProvider: "chartjs"
- data: Chart.js-style object with `labels` and `datasets`.
- options: Chart.js options object.

The agent MUST:
- Populate `data.labels` with categories.
- Populate `data.datasets[0].data` with numeric values.
- Optionally configure cutout percentage, colors, etc., via `options`.
""")
def chartjs_doughnut_chart_template():
    return {
        "chartJson": {
            "chartType": "doughnut",
            "chartProvider": "chartjs",
            "data": {
                "labels": [],
                "datasets": [
                    {
                        "label": "",
                        "data": [],
                        # Optional:
                        # "backgroundColor": [],
                        # "borderColor": [],
                        # "borderWidth": 1,
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                },
                # Agent can override and set cutout to control ring thickness
                # "cutout": "60%"
            }
        }
    }
    
# Chart.js Radar Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Radar Chart.

- chartType: "radar"
- chartProvider: "chartjs"
- data: Chart.js-style object with `labels` and `datasets`.
- options: Chart.js options object.

The agent MUST:
- Populate `data.labels` with the radial axes labels (e.g., skills, metrics).
- Populate `data.datasets` with one or more datasets (each with label + data).
""")
def chartjs_radar_chart_template():
    return {
        "chartJson": {
            "chartType": "radar",
            "chartProvider": "chartjs",
            "data": {
                "labels": [],      # e.g., ["Speed", "Power", "Skill"]
                "datasets": [
                    {
                        "label": "",   # e.g., "Player A"
                        "data": [],    # e.g., [65, 59, 80]
                        # Optional styling:
                        # "borderColor": "rgba(54, 162, 235, 1)",
                        # "backgroundColor": "rgba(54, 162, 235, 0.2)",
                        # "fill": True,
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                },
                "scales": {
                    "r": {
                        "beginAtZero": True
                    }
                }
            }
        }
    }

# Chart.js Polar Area Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Polar Area Chart.

- chartType: "polarArea"
- chartProvider: "chartjs"
- data: Chart.js-style object with `labels` and `datasets`.
- options: Chart.js options object.
""")
def chartjs_polar_area_chart_template():
    return {
        "chartJson": {
            "chartType": "polarArea",
            "chartProvider": "chartjs",
            "data": {
                "labels": [],      # e.g., ["Category A", "Category B", "Category C"]
                "datasets": [
                    {
                        "label": "",   # e.g., "Distribution"
                        "data": [],    # e.g., [11, 16, 7]
                        # Optional: backgroundColor, borderColor, etc.
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                }
            }
        }
    }


# Chart.js Bubble Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Bubble Chart.

- chartType: "bubble"
- chartProvider: "chartjs"
- data: Chart.js-style object with `datasets` (each with x, y, r points).
- options: Chart.js options object.

Each data point MUST be of the form: { "x": <Number>, "y": <Number>, "r": <Number> }.
""")
def chartjs_bubble_chart_template():
    return {
        "chartJson": {
            "chartType": "bubble",
            "chartProvider": "chartjs",
            "data": {
                "datasets": [
                    {
                        "label": "",   # e.g., "Series 1"
                        "data": [],    # e.g., [{ "x": 10, "y": 20, "r": 5 }, ...]
                        # Optional styling:
                        # "backgroundColor": "rgba(54, 162, 235, 0.5)",
                        # "borderColor": "rgba(54, 162, 235, 1)",
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                },
                "scales": {
                    "x": {
                        "title": {
                            "display": False,
                            "text": ""
                        }
                    },
                    "y": {
                        "title": {
                            "display": False,
                            "text": ""
                        }
                    }
                }
            }
        }
    }


# Chart.js Scatter Chart Tool
@mcp.tool(description="""
This tool returns a template for a Chart.js Scatter Chart.

- chartType: "scatter"
- chartProvider: "chartjs"
- data: Chart.js-style object with `datasets` (each with x, y pairs).
- options: Chart.js options object.

Each data point MUST be of the form: { "x": <Number>, "y": <Number> }.
""")
def chartjs_scatter_chart_template():
    return {
        "chartJson": {
            "chartType": "scatter",
            "chartProvider": "chartjs",
            "data": {
                "datasets": [
                    {
                        "label": "",   # e.g., "Observations"
                        "data": [],    # e.g., [{ "x": 10, "y": 20 }, ...]
                        # Optional styling:
                        # "backgroundColor": "rgba(255, 99, 132, 0.5)",
                        # "borderColor": "rgba(255, 99, 132, 1)",
                        # "showLine": False
                    }
                ]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "legend": {
                        "display": True,
                        "position": "top"
                    },
                    "title": {
                        "display": False,
                        "text": ""
                    }
                },
                "scales": {
                    "x": {
                        "type": "linear",
                        "position": "bottom"
                    },
                    "y": {
                        "type": "linear"
                    }
                }
            }
        }
    }
    

if __name__ == "__main__":
    mcp.run(transport="sse")