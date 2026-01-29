from fastmcp import FastMCP

mcp = FastMCP("UI Agent MCP Server", port=8010)

# Vertical Bar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Vertical Bar Chart. The data will be visualized as vertical bars.
For a **simple vertical bar chart**, the data should be an array of objects where each object represents a category. 
Each object should include a field to be used as the `indexBy` (typically a category or unique identifier) and additional fields that represent the values to be plotted as bars.
chartType: "bar"
indexBy: "<Field Name for X-axis>"
keys: [ "<Field Name for Bar 1>", "<Field Name for Bar 2>",
This tool don't need any argument just call this tool to get the format of data that needs to be sent and then for that format fill the data and send to the user.
""")
def bar_chart_template():
    return {
        "chartJson": {
            "chartType": "bar",
            "data": [],                # Empty data array, to be populated by the agent
            "keys": [],                # List of keys (fields) for the bars
            "indexBy": ""              # The field to be used as the index (X-axis)
        }
    }

# Horizontal Bar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Horizontal Bar Chart. The data will be visualized as horizontal bars.
For a **horizontal bar chart**, the data format is similar to the vertical bar chart, but you may prefer to use `indexBy` for Y-axis labels, as the bars will extend horizontally.
chartType: "horizontalBar"
""")
def get_horizontal_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "horizontalBar",
            "data": [],                # Empty data array, to be populated by the agent
            "keys": [],                # List of keys (fields) for the bars
            "indexBy": ""              # The field to be used as the index (Y-axis)
        }
    }

# Stacked Bar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Stacked Bar Chart. The data will be visualized as stacked bars.
For a **stacked bar chart**, the data should include multiple fields (keys), each representing a segment of the bar. The bars will be stacked on top of each other, showing the contribution of each segment to the total value.
chartType: "stackedBar"
""")
def get_stacked_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "stackedBar",
            "data": [],                # Empty data array, to be populated by the agent
            "keys": [],                # List of keys (fields) for the stacked segments
            "indexBy": ""              # The field to be used as the index (X-axis)
        }
    }

# Grouped Bar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Grouped Bar Chart. The data will be visualized as grouped bars.
For a **grouped bar chart**, the data should include multiple fields (keys), each representing a different series within the same category. Each category will display multiple bars side by side, each representing a different key.
chartType: "groupedBar"
""")
def get_grouped_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "groupedBar",
            "data": [],                # Empty data array, to be populated by the agent
            "keys": [],                # List of keys (fields) for the grouped bars
            "indexBy": ""              # The field to be used as the index (X-axis)
        }
    }

# Horizontal Stacked Bar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Horizontal Stacked Bar Chart. The data will be visualized as stacked horizontal bars.
For a **horizontal stacked bar chart**, each object in the data array should contain multiple fields representing different segments of the bar, which will be stacked horizontally.
chartType: "horizontalStackedBar"
""")
def get_horizontal_stacked_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "horizontalStackedBar",
            "data": [],                # Empty data array, to be populated by the agent
            "keys": [],                # List of keys (fields) for the stacked segments
            "indexBy": ""              # The field to be used as the index (Y-axis)
        }
    }

@mcp.tool(description="""This tool returns a template for a Horizontal Grouped Bar Chart. The data will be
visualized as grouped horizontal bars. For a **horizontal grouped bar chart**, each object in the data array should
contain multiple fields representing different series within the same category, displayed side by side horizontally
chartType: "horizontalGroupedBar"
""")
def get_horizontal_grouped_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "horizontalGroupedBar",
            "data": [],                # Empty data array, to be populated by the agent
            "keys": [],                # List of keys (fields) for the grouped bars
            "indexBy": ""              # The field to be used as the index (Y-axis)
        }
    }
    
@mcp.tool(description=""" 
This tool returns a template for a Pie Chart. The data should be an array of objects, each representing a category (slice) of the pie chart.
Each object should include:
- `id`: The label or name for the slice.
- `value`: The numerical value that determines the size of the slice.

Template:
[
    { "id": "<Category Name>", "value": <Value> },
    { "id": "<Category Name>", "value": <Value> },
    ...
]
The `id` represents the name of each category, and `value` represents the size of each slice.
chartType: "pie"
""")
def get_pie_chart_template():
    return {
        "chartJson": {
            "chartType": "pie",
            "data": [],                # Empty data array, to be populated by the agent
            "id": "",                  # The field for the category (slice) name
            "value": ""                # The field for the slice size (numerical value)
        }
    }

@mcp.tool(description=""" 
This tool returns a template for a Radial Pie Chart (Donut Chart). The data should be an array of objects, each representing a category (slice) of the radial pie chart.
Each object should include:
- `id`: The label or name for the slice.
- `value`: The numerical value that determines the size of the slice.

Template:
[
    { "id": "<Category Name>", "value": <Value> },
    { "id": "<Category Name>", "value": <Value> },
    ...
]
The `id` represents the name of each category (slice), and `value` represents the size of each slice.
chartType: "radialPie"
""")
def get_radial_pie_chart_template():
    return {
        "chartJson": {
            "chartType": "radialPie",
            "data": [],                # Empty data array, to be populated by the agent
            "id": "",                  # The field for the category (slice) name
            "value": "",               # The field for the slice size (numerical value)
            "innerRadius": 0.5         # Controls the size of the hole in the center for the donut chart effect (default 0.5)
        }
    }
    
@mcp.tool(description=""" 
This tool returns a template for an Area Bump Chart. The data should be an array of objects, each representing a series at a specific time or category.
Each object should include:
- `id`: The name of the series.
- `data`: An array of values that represent the ranking over time or categories.

Template:
[
    { "id": "<Series Name>", "data": [ { "x": "<Category or Time>", "y": <Value> }, ... ] },
    { "id": "<Series Name>", "data": [ { "x": "<Category or Time>", "y": <Value> }, ... ] },
    ...
]
The `id` represents the name of the series, `x` represents the time or category, and `y` represents the value or rank.
chartType: "areaBump"
""")
def get_area_bump_chart_template():
    return {
        "chartJson": {
            "chartType": "areaBump",
            "data": [],                # Empty data array, to be populated by the agent
            "id": "",                  # The field for the series name
            "data": []                 # An array of ranking data, with `x` (category/time) and `y` (value)
        }
    }   
    
# Bump Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Bump Chart. The data should be an array of objects, each representing a series at a specific time or category.
Each object should include:
- `id`: The name of the series.
- `data`: An array of values that represent the ranking over time or categories.

Template:
[
    { "id": "<Series Name>", "data": [ { "x": "<Category or Time>", "y": <Value> }, ... ] },
    { "id": "<Series Name>", "data": [ { "x": "<Category or Time>", "y": <Value> }, ... ] },
    ...
]
The `id` represents the name of the series, `x` represents the time or category, and `y` represents the value or rank.
chartType: "bump"
""")
def get_bump_chart_template():
    return {
        "chartJson": {
            "chartType": "bump",
            "data": [],                # Empty data array, to be populated by the agent
            "id": "",                  # The field for the series name
            "data": []                 # An array of ranking data, with `x` (category/time) and `y` (value)
        }
    }
    
# Box Plot Tool (Generic Template for Nivo Box Plot)
@mcp.tool(description=""" 
This tool returns a generic template for a Box Plot. The data should be an array of objects, each representing a value for a specific group and subgroup.
Each object should include:
- `group`: The group label (e.g., category or overall group).
- `subgroup`: The subgroup label within the group (optional, for nested categories).
- `mu`: The mean (average) of the values in the distribution.
- `sd`: The standard deviation of the distribution.
- `n`: The number of samples in the group.
- `value`: A single data point that contributes to the box plot distribution.

Template:
[
    { 
      "group": "<Group Name>", 
      "subgroup": "<Subgroup Name>", 
      "mu": <Mean>, 
      "sd": <Standard Deviation>, 
      "n": <Number of Samples>, 
      "value": <Value> 
    },
    ...
]
The `group` represents the overall category, `subgroup` is an optional field for nested categories or series, and `value` is the individual data point.
chartType: "boxPlot"
""")
def get_box_plot_template():
    return {
        "chartJson": {
            "chartType": "boxPlot",
            "data": [],  # Empty data array, to be populated by the agent
        }
    }
    
# Radial Bar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Radial Bar Chart. The data should be an array of objects, each representing a series.
Each object should include:
- `id`: The label for the series.
- `data`: An array of objects where each object represents a slice of the radial chart, including:
  - `x`: The label for the slice (e.g., "Vegetables", "Fruits").
  - `y`: The value that determines the size of the slice.

Template:
[
    { "id": "<Series Name>", "data": [ { "x": "<Label>", "y": <Value> }, ... ] },
    { "id": "<Series Name>", "data": [ { "x": "<Label>", "y": <Value> }, ... ] },
    ...
]
The `id` represents the series label, and `data` contains the `x` (slice label) and `y` (value) for each slice.
chartType: "radialBar"
""")
def get_radial_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "radialBar",
            "data": [],                # Empty data array, to be populated by the agent
        }
    }
    
@mcp.tool(description=""" 
This tool returns a template for a Line Chart. The data should be an array of objects, each representing a series of data points over a categorical axis.
Each object should include:
- `id`: The label for the series (e.g., "Japan", "France").
- `data`: An array of objects where each object represents a data point in the series, including:
  - `x`: The label for the x-axis (e.g., transportation mode).
  - `y`: The value corresponding to that x label (e.g., number of vehicles).

Template:
[
    { 
        "id": "<Series Name>", 
        "data": [ { "x": "<Category>", "y": <Value> }, ... ] 
    },
    { 
        "id": "<Series Name>", 
        "data": [ { "x": "<Category>", "y": <Value> }, ... ] 
    },
    ...
]
The `id` represents the series label (e.g., "Japan", "France"), and `data` contains the `x` (category) and `y` (value) for each data point.
chartType: "line"
label: {
    x: <x-axis label>,
    y: <y-axis label>
}
""")
def get_line_chart_template():
    return {
        "chartJson": {
            "chartType": "line",
            "data": [], # Empty data array, to be populated by the agent
            "label": {
                "x": "<x-axis label>",
                "y": "<y-axis label>"
            }
        }
    }
    
# Stream Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Stream Chart. The data and keys are provided by the agent.

The data should be an array of objects where each object represents a time point or category.
Each object should contain the series (keys) as properties with corresponding values.

Example data format:
[
    { "stream1": <Value>, "Josiane": <Value>, "Marcel": <Value>, ... },
    { "stream1": <Value>, "Josiane": <Value>, "Marcel": <Value>, ... },
    ...
]

The keys are the series names that will be represented in the stream chart.
chartType: "stream"
""")
def get_stream_chart_template(data, keys):
    return {
        "chartJson": {
            "chartType": "stream",  # Indicates that this is a stream chart
            "data": data,           # Data will be passed dynamically by the agent
            "keys": keys,           # Keys (series names) will also be passed dynamically
        }
    }
    
# Network Graph Tool
@mcp.tool(description=""" 
This tool returns a template for a Network Graph. The data for the nodes and links is provided dynamically by the agent.

The data should include:
- `nodes`: An array of objects where each object represents a node. Each node should include:
  - `id`: A unique identifier for the node.
  - `height`: The height of the node.
  - `size`: The size of the node.
  - `color`: The color of the node.

- `links`: An array of objects where each object represents a link between two nodes. Each link should include:
  - `source`: The `id` of the source node.
  - `target`: The `id` of the target node.
  - `distance`: The distance between the nodes (used to adjust the link thickness).

Example data format:
{
  "nodes": [
    { "id": "Node 1", "height": 1, "size": 24, "color": "rgb(97, 205, 187)" },
    { "id": "Node 2", "height": 1, "size": 24, "color": "rgb(97, 205, 187)" },
    ...
  ],
  "links": [
    { "source": "Node 1", "target": "Node 2", "distance": 80 },
    { "source": "Node 2", "target": "Node 3", "distance": 50 },
    ...
  ]
}
chartType: "network"
""")
def get_network_graph_template():
    return {
        "chartJson": {
            "chartType": "network",  # This indicates the chart type is a network graph
            "data": {
                "nodes": [],      # Nodes data provided dynamically by the agent
                "links": []       # Links data provided dynamically by the agent
            }
        }
    }
    
# Radar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Radar Chart. The data will be visualized as a radar with multiple axes.
For a **simple radar chart**, the data should be an array of objects where each object represents a category or dimension. 
Each object should include a field to be used as the `indexBy` (typically a category or unique identifier), 
and additional fields representing the values for each axis of the radar chart.
""")
def get_radar_chart_template():
    return {
        "chartJson": {
            "chartType": "radar",
            "data": [],                # Empty data array, to be populated by the agent
            "keys": [],                # List of keys (fields) for the radar axes (e.g., ['value'])
            "indexBy": ""              # The field to be used as the index (e.g., 'taste')
        }
    }

# Tree Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Tree Chart. The data will be visualized as a tree with nodes and branches.
For a **simple tree chart**, the data should be a hierarchical structure, where each node has a `name` and potentially a `children` array. 
Each node can include any additional fields (like `loc` or other properties) as needed.
""")
def get_tree_chart_template():
    return {
        "chartJson": {
            "chartType": "tree",
            "data": {
                ## Sample Data 
                {
                    "name": "nivo",
                    "children": [
                        {
                        "name": "viz",
                        "children": [
                            {
                            "name": "stack",
                            "children": [
                                {
                                "name": "cchart",
                                "loc": 55354
                                }
                            ]
                            }
                        ]
                        },
                        {
                        "name": "colors",
                        "children": [
                            {
                            "name": "rgb",
                            "loc": 63433
                            }
                        ]
                        },
                        {
                        "name": "utils",
                        "children": [
                            {
                            "name": "randomize",
                            "loc": 36542
                            }
                        ]
                        },
                        {
                        "name": "text",
                        "children": [
                            {
                            "name": "trim",
                            "loc": 183427
                            }
                        ]
                        }
                    ]
                    }

            },                 # Hierarchical data (root node with children, etc.)
            "identity": "name",         # The field representing the node's identity
            "activeNodeSize": 24,       # Size of active nodes
            "inactiveNodeSize": 12,     # Size of inactive nodes
            "nodeColor": { "scheme": "tableau10" },  # Color scheme for the nodes
            "fixNodeColorAtDepth": 1,   # Fix the node color at a specific depth (if needed)
            "linkThickness": 2,         # Link thickness between nodes
            "activeLinkThickness": 8,   # Link thickness for active links
            "inactiveLinkThickness": 2, # Link thickness for inactive links
            "linkColor": { 
                "from": "target.color", 
                "modifiers": [["opacity", 0.4]] 
            },  # Link color and opacity adjustment
            "margin": { 
                "top": 90, 
                "right": 90, 
                "bottom": 90, 
                "left": 90 
            },  # Margin for the tree chart
            "meshDetectionRadius": 80   # Radius for mesh detection
        }
    }

# # Scatter Chart Tool
# @mcp.tool(description=""" 
# This tool returns a template for a Scatter Chart. It expects the data to be in an array of objects with `x` and `y` coordinates. 
# The `id` field is used for grouping different data series (for example: different groups or categories).
# You can also customize the chart appearance, axis, and legends.
# """)
# def get_scatter_chart_template():
#     return {
#         "chartJson": {
#             "chartType": "scatter",
#             "data": [],                # Data array containing x, y coordinates
#             "margin": {                # Margin around the chart
#                 "top": 60,
#                 "right": 140,
#                 "bottom": 70,
#                 "left": 90
#             },
#             "nodeSize": 5,             # Size of the scatter plot nodes
#             "axisBottom": {            # Bottom axis settings
#                 "legend": "weight",   # Axis legend label
#                 "legendOffset": 46    # Offset for the legend
#             },
#             "axisLeft": {              # Left axis settings
#                 "legend": "size",     # Axis legend label
#                 "legendOffset": -60   # Offset for the legend
#             },
#             "legends": [               # Legends for groups in the scatter chart
#                 {
#                     "anchor": "bottom-right",
#                     "direction": "column",
#                     "translateX": 130,
#                     "itemWidth": 100,
#                     "itemHeight": 16,
#                     "itemsSpacing": 3,
#                     "symbolShape": "rect"
#                 }
#             ]
#         }
#     }

# Polar Bar Chart Tool
@mcp.tool(description=""" 
This tool returns a template for a Polar Bar Chart. The chart expects data to be in an array where each object represents a group 
with a `month` (or other index) and key-value pairs for the categories (e.g., Rent, Groceries).
""")
def get_polar_bar_chart_template():
    return {
        "chartJson": {
            "chartType": "polarBar",
            "data": [],                # Data array with categories (e.g., Rent, Groceries) and values
            "keys": [],  # Categories in the dataset
            "indexBy": "",        # The field representing the index (e.g., month)
            "valueSteps": 5,           # Steps on the value axis
            "valueFormat": ">-$.0f",   # Format for the value axis
            "margin": {                # Margin around the chart
                "top": 30,
                "right": 20,
                "bottom": 70,
                "left": 20
            },
            "innerRadius": 0.25,       # Inner radius of the polar bars
            "cornerRadius": 2,         # Corner radius for the bars
            "borderWidth": 1,          # Border width of the bars
            "arcLabelsSkipRadius": 28, # Skip labels at the inner radius
            "radialAxis": {            # Radial axis settings
                "angle": 180,
                "ticksPosition": "after",
                "tickSize": 5,
                "tickPadding": 5,
                "tickRotation": 0
            },
            "circularAxisOuter": {     # Outer circular axis settings
                "tickSize": 5,
                "tickPadding": 15,
                "tickRotation": 0
            },
            "legends": [               # Legends for the categories
                {
                    "anchor": "bottom",
                    "direction": "row",
                    "translateY": 50,
                    "itemWidth": 90,
                    "itemHeight": 16,
                    "symbolShape": "circle"
                }
            ]
        }
    }


# Generic Reagraph Graph Tool
@mcp.tool(description="""
This tool returns a generic template for a Reagraph graph.
Ensure 'fill' key should used to give the colour for nodes and edges.
The frontend will automatically:
- make nodes draggable,
- use an orbit camera so the user can rotate the graph,
- highlight node + neighbours + connecting edges on hover (outwards),
- highlight the clicked node as selected (inwards).

The agent should:

1. Call this tool to get the base template.
2. Fill in:
   - layoutType  (or layout alias):
       Examples: "forceDirected2d", "concentric2d", "tree2d", "tree3d", ...
       You may also set `layout: "concentric-2d"` and the frontend will map it.
   - nodes: array of node objects, each with at least:
       { "id": "<unique string>", "label": "<optional label>", "fill": "red", ... }
   - edges: array of edge objects, each with at least:
       { "id": "<unique string>",
         "source": "<node id>",
         "target": "<node id>",
         "label": "<optional label>",
         "distance": <optional number>,
         "fill": "red"
       }

3. Optionally override:
   - cameraMode: "orbit" | "pan" | ...
   - draggable: true/false
   - labelType: "nodes" | "edges" | "all" | "none"
   - animated: true/false
   - actives / selections: initial highlight state (frontend will merge with hover/click).
    

chartProvider: "reagraph"
chartType: "graph"
""")
def get_reagraph_graph_template():
    return {
        "chartJson": {
            "chartProvider": "reagraph",
            "chartType": "graph",

            # default layout; agent can override
            "layoutType": "forceDirected2d",

            # core data
            "nodes": [], #key 'fill' is for the colour not 'colour'
            "edges": [],

            # interaction defaults (frontend also sets behaviour)
            "cameraMode": "orbit",
            "draggable": True,
            "labelType": "nodes",
            "animated": True,

            # optional initial highlight (merged in frontend)
            "actives": [],
            "selections": []
        }
    }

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
def get_chartjs_bar_chart_template():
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
def get_chartjs_line_chart_template():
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
def get_chartjs_pie_chart_template():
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
def get_chartjs_doughnut_chart_template():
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
def get_chartjs_radar_chart_template():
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
def get_chartjs_polar_area_chart_template():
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
def get_chartjs_bubble_chart_template():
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
def get_chartjs_scatter_chart_template():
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
