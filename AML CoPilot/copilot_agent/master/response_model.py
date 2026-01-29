from pydantic import BaseModel , Field
from typing import List, Optional , Any, Union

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

    # Optional fields specific to Choropleth charts
    colors: Optional[str] = Field("nivo", description="Color scheme for the choropleth (e.g., 'nivo').")
    domain: Optional[List[float]] = Field([0, 1000000], description="Value range to be mapped to colors.")
    unknownColor: Optional[str] = Field("#666666", description="Color for areas without data in the choropleth.")
    label: Optional[str] = Field("", description="Label field for each geographical area (e.g., 'properties.name').")
    valueFormat: Optional[str] = Field(".2s", description="Format for displaying values (e.g., '.2s').")
    enableGraticule: Optional[bool] = Field(True, description="Show graticule lines (lat/lon lines).")
    graticuleLineColor: Optional[str] = Field("#dddddd", description="Color of graticule lines.")
    borderWidth: Optional[float] = Field(0.5, description="Border width for geographical features.")
    borderColor: Optional[str] = Field("#152538", description="Border color for geographical features.")


class InteractionPayload(BaseModel):
    message: str
    intent: str
    target: Optional[str] = None
    data: Optional[Any] = None

class Interaction(BaseModel):
    event: str  
    action: str  
    payload: InteractionPayload  

class DomNode(BaseModel):
    tag: str  
    role: Optional[str] = None 
    style: Optional[Any] = None 
    text: Optional[str] = None  
    children: Any = [] 

class WidgetLayout(BaseModel):
    direction: str
    wrap: bool
    align: str
    gap: str
    maxPerRow: Optional[int] = None

class CardState(BaseModel):
    selected: Optional[bool] = False
    disabled: Optional[bool] = False
    highlight: Optional[str] = 'default'

class SmallCardItem(BaseModel):
    id: str
    kind: Optional[str] = None
    state: Optional[CardState] = None
    interactions: List[Interaction]
    dom: DomNode


class BigCardItem(SmallCardItem):
    pass

class CarouselItem(SmallCardItem):
    pass

class FormOption(BaseModel):
    label: str
    value: str

class FormField(BaseModel):
    name: str
    label: str
    fieldType: str
    required: bool
    placeholder: Optional[str] = None
    helpText: Optional[str] = None
    options: Optional[List[FormOption]] = []

class FormSubmit(BaseModel):
    label: str
    action: str
    payload: InteractionPayload

class FormReset(BaseModel):
    label: str
    enabled: bool
    payload: InteractionPayload


class FormWidget(BaseModel):
    title: Optional[str] = ""
    description: Optional[str] = ""
    layout: WidgetLayout
    fields: List[FormField]
    submit: FormSubmit
    reset: Optional[FormReset] = None

class EventMetadata(BaseModel):
    location: Optional[str] = None
    description: Optional[str] = None
    attendees: Optional[List[str]] = []

class Event(BaseModel):
    id: str
    title: str
    start: str
    end: str
    allDay: bool
    tone: Optional[str] = 'default'
    metadata: Optional[EventMetadata] = None


class CalendarWidget(BaseModel):
    title: Optional[str] = ""
    view: str = 'week'
    timeZone: str = "Asia/Kolkata"
    events: List[Event]

class WidgetBase(BaseModel):
    schemaVersion: str
    widgetType: str
    widgetId: str
    layout: WidgetLayout
    items: List[Union[SmallCardItem, BigCardItem, CarouselItem, FormField, Event]]
    # items: List[SmallCardItem]

# class WidgetJson(BaseModel):
#     widget: WidgetBase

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
