import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from pydantic import BaseModel , Field
from typing import List, Optional
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

from .master_prompt import MASTER_SYSTEM_PROMPT
from .master_tools import master_tool_list

load_dotenv()


class ChartJson(BaseModel):
    """
    Represents the details for the chart and Reagraph output.
    """
    chartType: str = Field(..., description="Type of chart in camelCase format (e.g., 'horizontalBar').")
    chartProvider: Optional[str] = Field(..., description="Should be 'chartjs' or 'reagraph' for respective chart type. For nivo this can be empty."),
    data: Optional[str] = Field(..., description="The data to render the chart, usually a dictionary with labels and values."),
    nodes: Optional[List[str]] = Field(
        ...,
        description=(
            "A list of strings representing node data, where each string is a "
            "JSON-encoded dictionary. Each dictionary should include the following keys: "
            "'id' (str or int): Unique identifier for the node, "
            "'label' (str): A human-readable label for the node, "
            "'fill' (str): fill style for the node, among other optional keys. "
            "Additional keys may include 'size', 'shape', etc."
        )
    )
    edges: Optional[List[str]] = Field(
        ...,
        description=(
            "A list of strings representing edge data, where each string is a JSON-encoded dictionary. "
            "Each dictionary should include the following keys: "
            "'id' (str or int): Unique identifier for the edge, "
            "'source' (str or int): The 'id' of the node from which the edge originates, "
            "'target' (str or int): The 'id' of the node at the target of the edge, "
            "'distance' (float): A numeric value representing the distance or weight of the edge, "
            "'fill' (str): fill style for the edge, among other optional keys. "
            "Additional keys may include 'label', 'direction', etc."
        )
    )
    indexBy: Optional[str] = Field(None, description="The key to index the chart by (if required for specific chart types).")
    keys: Optional[List[str]] = Field(None, description="The keys to extract data for the chart (if required).")


class WidgetJson(BaseModel):
    """
    Represents the details for the widget output.
    """
    widget: str = Field(..., description="The JSON configuration for the widget, based on the specific widget tool schema.")

class ResponseModel(BaseModel):
    """
    A generic response model representing the output from an agent. This model supports different types 
    of responses, including text-based content, charts, and interactive widgets. It is designed to 
    provide a flexible structure for handling diverse formats of response data.
    """

    body: str = Field(..., description=(
        "The primary message content of the response, formatted using Markdown. "
        "This field should contain textual information such as summaries, descriptions, or explanations. "
        "Markdown formatting allows for rich text features like bold, italics, links, lists, and more."
    ))

    chartJson: Optional[ChartJson] = Field(
        None,
        description=(
            "An optional field containing chart or graph data in JSON format. "
            "This field is populated when the response includes a chart, graph, or visual data representation. "
            "If this field is not provided, the response does not include any chart or graph."
            "If the same chart type is available in both Nivo and Chart.js, prefer Chart.js over Nivo"
            "The structure of the chart or graph is expected to follow the `ChartJson` model."
        )
    )

    widgetJson: Optional[WidgetJson] = Field(
        None,
        description=(
            "An optional field containing data for interactive widgets in JSON format. "
            "This field is populated when the response includes a widget (e.g., a form, table, slider, or any "
            "other interactive component). If this field is not provided, the response does not include any widget. "
            "Note: Reagraph charts should not be included in this field. For visualizations or graphs, use the `chartJson` field instead."
        )
    )



# class ResponseModel(BaseModel):
#     """
#     A generic response model representing the output from an agent. This model supports different types 
#     of responses, including text-based content, charts, and interactive widgets. It is designed to 
#     provide a flexible structure for handling diverse formats of response data.
#     """

#     body: str = Field(..., description=(
#         "The primary message content of the response, formatted using Markdown. "
#         "This field should contain textual information such as summaries, descriptions, or explanations. "
#         "Markdown formatting allows for rich text features like bold, italics, links, lists, and more."
#     ))

#     chartJson: Optional[List[ChartJson]] = Field(
#         None,
#         description=(
#             "An optional field containing a list of chart or graph data in JSON format. "
#             "This field is populated when the response includes multiple charts, graphs, or visual data representations. "
#             "If this field is not provided, the response does not include any chart or graph. "
#             "Each element in the list should follow the `ChartJson` model, representing individual chart data."
#         )
#     )

#     widgetJson: Optional[WidgetJson] = Field(
#         None,
#         description=(
#             "An optional field containing data for interactive widgets in JSON format. "
#             "This field is populated when the response includes a widget (e.g., a form, table, slider, or any "
#             "other interactive component). If this field is not provided, the response does not include any widget. "
#             "Note: Reagraph charts should not be included in this field. For visualizations or graphs, use the `chartJson` field instead."
#         )
#     )



async def create_master_agent():
    """
    Creates and returns the main Master Reasoning Agent
    using the new, high-level create_agent constructor.
    """
    
    # 1. Initialize the LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0, 
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )

    client = MultiServerMCPClient({
        "main":{
            "url":"http://localhost:8010/sse",
            "transport":"sse"
        },
        "widget": {
            "url":"http://localhost:8030/sse",
            "transport":"sse"
        }
    })

    mcp_tools = await client.get_tools()

    for i in mcp_tools:
        master_tool_list.append(i)

    agent_executor = create_agent(
        model=llm,                 
        tools=master_tool_list,   
        system_prompt=MASTER_SYSTEM_PROMPT, 
        debug=True,   
        checkpointer= InMemorySaver(),
        response_format= ResponseModel
    )

    return agent_executor