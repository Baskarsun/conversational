# from fastmcp import FastMCP

# mcp = FastMCP(name="WidgetServer", version="1.0.0", port=8030)


# @mcp.tool(description="""
# Generate a single rich UI widget as a JSON string.

# Use this when the reply should be shown as a structured widget (cards, carousel, form, calendar) instead of plain text.

# Return a SINGLE JSON STRING (no extra text) representing an object:
# {
#   "widget": {
#     "schemaVersion": "1.0",
#     "widgetType": "small_cards | big_cards | carousel | form | calendar",
#     "widgetId": "<string>",
#     "...type-specific fields described below..."
#   }
# }

# COMMON RULES
# - Inline CSS ONLY in "style" objects (camelCase keys, no class names, no JS).
# - Host handles base spacing, card size and layout; keep styles minimal and consistent.
# - Interactions are declarative objects:
#   { "event": "click", "action": "emit_event | open_url | copy", "payload": { ... } }.
# - For ANY "emit_event" interaction or form submit, you MUST use this payload shape:

#   "payload": {
#     "message": "<short natural-language instruction that the host will send to the chat endpoint>",
#     "intent": "<machine_friendly_action_slug, e.g. 'book_appointment' | 'show_more_details' | 'filter_results'>",
#     "target": "<optional main entity, e.g. 'advisor:ava_bennett' | 'account:savings'>",
#     "data": {
#       // optional structured data used by the backend or model
#     }
#   }

#   The host will:
#   - send `payload.message` as the user message to the chat endpoint
#   - forward `intent`, `target`, and `data` as metadata.

# WIDGET TYPES

# 1) small_cards / big_cards
#   widget.widgetType = "small_cards" or "big_cards"
#   Fields:
#   - layout: {
#       "direction": "row | column",
#       "wrap": true | false,
#       "align": "start | center | end",
#       "gap": "xs | sm | md | lg",
#       "maxPerRow": <integer>
#     }
#   - items: [
#       {
#         "id": "<string>",
#         "kind": "<string or null>",
#         "state": {
#           "selected": true | false,
#           "disabled": true | false,
#           "highlight": "default | info | success | warning | danger"
#         },
#         "interactions": [
#           {
#             "event": "click",
#             "action": "emit_event | open_url | copy",
#             "payload": { ... see common payload rules ... }
#           },
#           ...
#         ],
#         "dom": {
#           "tag": "<html tag, e.g. 'article' or 'div'>",
#           "role": "<optional>",
#           "style": { ... inline CSS ... },
#           "text": "<optional>",
#           "children": [ ... nested dom nodes with same structure ... ]
#         }
#       },
#       ...
#     ]

# 2) carousel
#   widget.widgetType = "carousel"
#   Fields:
#   - layout: {
#       "align": "start | center | end",
#       "gap": "xs | sm | md | lg"
#     }
#   - itemsPerView: <number, e.g. 1 or 1.2>
#   - items: [ card-like items with the SAME shape as in small_cards/big_cards "items" ]

# 3) form
#   widget.widgetType = "form"
#   Fields:
#   - title: "<string>",
#   - description: "<optional string>",
#   - layout: {
#       "direction": "column | row",
#       "gap": "xs | sm | md | lg",
#       "columns": <optional integer number of columns when direction='row'>
#     }
#   - fields: [
#       {
#         "name": "<string>",
#         "label": "<string>",
#         "fieldType": "text | textarea | select | date | checkbox | radio",
#         "required": true | false,
#         "placeholder": "<optional>",
#         "helpText": "<optional>",
#         "options": [ { "label": "<string>", "value": "<string>" }, ... ] // for select/radio
#       },
#       ...
#     ]
#   - submit: {
#       "label": "<string>",
#       "action": "emit_event",
#       "payload": {
#         "message": "<what should the host send to the chat endpoint when the form is submitted>",
#         "intent": "<e.g. 'book_appointment'>",
#         "target": "<e.g. 'advisor:ava_bennett'>",
#         "data": {
#           // DO NOT put form field values here; the host will add them.
#           // Use this for static context like advisorId, productId, etc.
#         }
#       }
#     }
#   - reset: {
#       "label": "<string>",
#       "enabled": true | false,
#       "payload": {
#         "message": "<optional message when user resets the form>",
#         "intent": "<optional, e.g. 'reset_form'>",
#         "target": "<optional>",
#         "data": { }
#       }
#     }

# 4) calendar
#   widget.widgetType = "calendar"
#   Fields:
#   - title: "<optional string>",
#   - view: "month | week | day | agenda",
#   - timeZone: "<IANA tz, e.g. 'Asia/Kolkata'>",
#   - events: [
#       {
#         "id": "<string>",
#         "title": "<string>",
#         "start": "<ISO datetime>",
#         "end": "<ISO datetime>",
#         "allDay": true | false,
#         "tone": "default | info | success | warning | danger"
#       },
#       ...
#     ]
# """)
# def widget_tool():
#     return "use this tool to create widgets get the widget template from the description"


# if __name__ == "__main__":
#     mcp.run(transport="sse")

from fastmcp import FastMCP
import json

mcp = FastMCP(name="WidgetServer", version="1.0.0", port=8030)

# Common description header you can reuse in each tool
COMMON_HEADER = """
Return a SINGLE JSON STRING (no extra text) representing:

{
  "widget": {
    "schemaVersion": "1.0",
    "widgetType": "<type>",
    "widgetId": "<string>",
    ...
  }
}

- Inline CSS ONLY in "style" objects (camelCase keys).
- For any "emit_event" or form submit, payload MUST have:
  {
    "message": "<short natural-language instruction>",
    "intent": "<machine_friendly_action_slug>",
    "target": "<optional target>",
    "data": { }
  }
"""

# 1) Small cards template
@mcp.tool(description=f"""
This tool returns a GENERIC JSON TEMPLATE for a 'small_cards' widget.

Use this when you want a compact grid of small, clickable cards such as:
- Quick actions (e.g. "View statement", "Download report")
- Short recommendations
- Filter chips / option selectors

The agent is responsible for populating the `items` array with actual cards.

STRUCTURE EXPECTATION
----------------------
The returned JSON has the shape:

{{
  "widget": {{
    "schemaVersion": "1.0",
    "widgetType": "small_cards",
    "widgetId": "small_cards_template",
    "layout": {{
      "direction": "row" | "column",
      "wrap": true | false,
      "align": "start" | "center" | "end" | "stretch",
      "gap": "sm" | "md" | "lg",
      "maxPerRow": <number>
    }},
    "items": [
      // To be filled by the agent.
      // Each item SHOULD follow this conceptual shape:
      // {{
      //   "id": "<unique_card_id>",
      //   "kind": "<domain_specific_type>",
      //   "state": {{
      //     "selected": bool,
      //     "disabled": bool,
      //     "highlight": "default" | "info" | "warning" | "danger" | "success"
      //   }},
      //   "interactions": [
      //     {{
      //       "event": "click",
      //       "action": "emit_event",
      //       "payload": {{
      //         "message": "<short description of what user did>",
      //         "intent": "<machine_friendly_action_slug>",
      //         "target": "<optional target identifier>",
      //         "data": {{ ...additional structured data... }}
      //       }}
      //     }}
      //   ],
      //   "dom": {{
      //     "tag": "article" | "button" | "div",
      //     "role": "button" | "group" | "region",
      //     "style": {{ /* inline CSS, camelCase keys */ }},
      //     "text": "<optional plain text>",
      //     "children": [ /* optional nested DOM nodes */ ]
      //   }}
      // }}
    ]
  }}
}}

{COMMON_HEADER}

This tool takes NO arguments and returns an EMPTY template. The agent MUST fill `items` according to the use case.
""")
def small_cards_widget_template() -> str:
    template = {
        "widget": {
            "schemaVersion": "1.0",
            "widgetType": "small_cards",
            "widgetId": "small_cards_template",
            "layout": {
                "direction": "row",
                "wrap": True,
                "align": "start",
                "gap": "md",
                "maxPerRow": 3
            },
            "items": []
        }
    }
    return json.dumps(template)


# 2) Big cards template
@mcp.tool(description=f"""
This tool returns a GENERIC JSON TEMPLATE for a 'big_cards' widget.

Use this for richer, detailed cards such as:
- Account / portfolio summaries
- Detailed product or plan cards
- Advisor / entity profiles

These cards usually contain multiple text sections, labels, and optional actions.

STRUCTURE EXPECTATION
----------------------
The returned JSON has the shape:

{{
  "widget": {{
    "schemaVersion": "1.0",
    "widgetType": "big_cards",
    "widgetId": "big_cards_template",
    "layout": {{
      "direction": "column" | "row",
      "wrap": false | true,
      "align": "start" | "center" | "end" | "stretch",
      "gap": "sm" | "md" | "lg",
      "maxPerRow": <number>
    }},
    "items": [
      // To be filled by the agent.
      // Each item SHOULD follow this conceptual shape:
      // {{
      //   "id": "<unique_card_id>",
      //   "kind": "<domain_specific_type>",
      //   "state": {{
      //     "selected": bool,
      //     "disabled": bool,
      //     "highlight": "default" | "info" | "warning" | "danger" | "success"
      //   }},
      //   "interactions": [
      //     {{
      //       "event": "click",
      //       "action": "emit_event",
      //       "payload": {{
      //         "message": "<short description of what user did>",
      //         "intent": "<machine_friendly_action_slug>",
      //         "target": "<optional target identifier>",
      //         "data": {{ ...additional structured data... }}
      //       }}
      //     }}
      //   ],
      //   "dom": {{
      //     "tag": "article" | "section" | "div",
      //     "role": "region" | "group",
      //     "style": {{ /* inline CSS, camelCase keys */ }},
      //     "children": [
      //       // Nested DOM nodes for title, subtitle, metrics, etc.
      //     ]
      //   }}
      // }}
    ]
  }}
}}

{COMMON_HEADER}

This tool takes NO arguments and returns an EMPTY template. The agent MUST populate `items` with meaningful big cards.
""")
def big_cards_widget_template() -> str:
    template = {
        "widget": {
            "schemaVersion": "1.0",
            "widgetType": "big_cards",
            "widgetId": "big_cards_template",
            "layout": {
                "direction": "column",
                "wrap": False,
                "align": "start",
                "gap": "md",
                "maxPerRow": 1
            },
            "items": []
        }
    }
    return json.dumps(template)


# 3) Carousel template
@mcp.tool(description=f"""
This tool returns a GENERIC JSON TEMPLATE for a 'carousel' widget.

Use this for horizontally scrollable content such as:
- Highlighted recommendations
- Steps in a journey
- Featured products, articles, or offers

The carousel groups a set of cards that can be scrolled horizontally.

STRUCTURE EXPECTATION
----------------------
The returned JSON has the shape:

{{
  "widget": {{
    "schemaVersion": "1.0",
    "widgetType": "carousel",
    "widgetId": "carousel_template",
    "layout": {{
      "align": "start" | "center" | "end" | "stretch",
      "gap": "sm" | "md" | "lg"
    }},
    "itemsPerView": <number>,   // e.g. 1, 1.2, 2, etc.
    "items": [
      // To be filled by the agent.
      // Each item SHOULD follow this conceptual shape:
      // {{
      //   "id": "<unique_card_id>",
      //   "kind": "<domain_specific_type>",
      //   "state": {{
      //     "selected": bool,
      //     "disabled": bool,
      //     "highlight": "default" | "info" | "warning" | "danger" | "success"
      //   }},
      //   "interactions": [
      //     {{
      //       "event": "click",
      //       "action": "emit_event",
      //       "payload": {{
      //         "message": "<short description of what user did>",
      //         "intent": "<machine_friendly_action_slug>",
      //         "target": "<optional target identifier>",
      //         "data": {{ ...additional structured data... }}
      //       }}
      //     }}
      //   ],
      //   "dom": {{
      //     "tag": "article" | "section" | "div",
      //     "role": "group" | "region",
      //     "style": {{ /* inline CSS, camelCase keys */ }},
      //     "text": "<optional text>",
      //     "children": [ /* optional nested DOM nodes */ ]
      //   }}
      // }}
    ]
  }}
}}

{COMMON_HEADER}

This tool takes NO arguments and returns an EMPTY template. The agent MUST populate `items` with carousel cards.
""")
def carousel_widget_template() -> str:
    template = {
        "widget": {
            "schemaVersion": "1.0",
            "widgetType": "carousel",
            "widgetId": "carousel_template",
            "layout": {
                "align": "start",
                "gap": "md"
            },
            "itemsPerView": 1.2,
            "items": []
        }
    }
    return json.dumps(template)


# 4) Form template
@mcp.tool(description=f"""
This tool returns a GENERIC JSON TEMPLATE for a 'form' widget.

Use this for structured data capture such as:
- Booking / appointment forms
- Filter/search forms
- Feedback or information capture

The agent is responsible for defining fields, labels, validation rules, and submit/reset behavior.

STRUCTURE EXPECTATION
----------------------
The returned JSON has the shape:

{{
  "widget": {{
    "schemaVersion": "1.0",
    "widgetType": "form",
    "widgetId": "form_template",
    "title": "<optional form title>",
    "description": "<optional form description>",
    "layout": {{
      "direction": "column" | "row",
      "gap": "sm" | "md" | "lg"
    }},
    "fields": [
      // To be filled by the agent.
      // Each field SHOULD follow this conceptual shape:
      // {{
      //   "name": "<field_name_identifier>",
      //   "label": "<user_visible_label>",
      //   "fieldType": "text" | "textarea" | "select" | "radio" | "checkbox" | "date" | "number" | ...,
      //   "required": bool,
      //   "placeholder": "<optional placeholder>",
      //   "helpText": "<optional helper text>",
      //   "options": [   // for select / radio / checkbox
      //     {{ "value": "<value>", "label": "<label>" }}
      //   ]
      // }}
    ],
    "submit": {{
      "label": "<button label>",
      "action": "emit_event",
      "payload": {{
        "message": "<short description of user submit action>",
        "intent": "<machine_friendly_action_slug>",
        "target": "<optional target identifier>",
        "data": {{ /* form data will be attached here at runtime */ }}
      }}
    }},
    "reset": {{
      "label": "<button label>",
      "enabled": true | false,
      "payload": {{
        "message": "<short description of user reset action>",
        "intent": "<machine_friendly_action_slug>",
        "target": "<optional target identifier>",
        "data": {{}}
      }}
    }}
  }}
}}

{COMMON_HEADER}

This tool takes NO arguments and returns an EMPTY template. The agent MUST populate `fields`, `submit`, and `reset` as needed.
""")
def form_widget_template() -> str:
    template = {
        "widget": {
            "schemaVersion": "1.0",
            "widgetType": "form",
            "widgetId": "form_template",
            "title": "",
            "description": "",
            "layout": {
                "direction": "column",
                "gap": "md"
            },
            "fields": [],
            "submit": {
                "label": "",
                "action": "emit_event",
                "payload": {
                    "message": "",
                    "intent": "",
                    "target": "",
                    "data": {}
                }
            },
            "reset": {
                "label": "",
                "enabled": True,
                "payload": {
                    "message": "",
                    "intent": "",
                    "target": "",
                    "data": {}
                }
            }
        }
    }
    return json.dumps(template)


# 5) Calendar template
@mcp.tool(description=f"""
This tool returns a GENERIC JSON TEMPLATE for a 'calendar' widget.

Use this for visualizing schedules, events, or appointments such as:
- User calendars
- Task / reminder timelines
- Booking slots

The agent is responsible for creating and populating the `events` array.

STRUCTURE EXPECTATION
----------------------
The returned JSON has the shape:

{{
  "widget": {{
    "schemaVersion": "1.0",
    "widgetType": "calendar",
    "widgetId": "calendar_template",
    "title": "<optional calendar title>",
    "view": "day" | "week" | "month",
    "timeZone": "<IANA timezone string, e.g. 'Asia/Kolkata'>",
    "events": [
      // To be filled by the agent.
      // Each event SHOULD follow this conceptual shape:
      // {{
      //   "id": "<event_id>",
      //   "title": "<event title>",
      //   "start": "<ISO8601 datetime string>",
      //   "end": "<ISO8601 datetime string>",
      //   "allDay": bool,
      //   "tone": "default" | "info" | "warning" | "danger" | "success",
      //   "metadata": {{ /* optional extra data for agent/backend */ }}
      // }}
    ]
  }}
}}

{COMMON_HEADER}

This tool takes NO arguments and returns an EMPTY template. The agent MUST populate `events` according to the scheduling context.
""")
def calendar_widget_template() -> str:
    template = {
        "widget": {
            "schemaVersion": "1.0",
            "widgetType": "calendar",
            "widgetId": "calendar_template",
            "title": "",
            "view": "week",
            "timeZone": "Asia/Kolkata",
            "events": []
        }
    }
    return json.dumps(template)


if __name__ == "__main__":
    mcp.run(transport="sse")
