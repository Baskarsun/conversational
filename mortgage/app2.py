from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, UUID4
from sqlalchemy import create_engine, Column, String, TIMESTAMP, UUID, ForeignKey, TEXT, Boolean
from sqlalchemy.orm import sessionmaker, relationship, declarative_base
import os
import bcrypt
from dotenv import load_dotenv
from pydantic import BaseModel , Field
import uuid
from datetime import datetime, timedelta
from fastapi.middleware.cors import CORSMiddleware
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import List, Dict, Optional, Any , Union
from langchain_mcp_adapters.client import MultiServerMCPClient
from contextlib import asynccontextmanager
from langgraph.checkpoint.memory import InMemorySaver
from fastapi.responses import StreamingResponse
from langchain_core.messages import SystemMessage, HumanMessage
import json
from fastapi import WebSocket, WebSocketDisconnect
import re
# from Mcpserver import extract_web_content

# -----------------------------------------------------------
# ENV & DB SETUP
# -----------------------------------------------------------
load_dotenv()


# ------------------------------------------------------------
# Connection Manger
# ------------------------------------------------------------
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.setdefault(user_id, []).append(websocket)

    def disconnect(self, user_id: str, websocket: WebSocket):
        conns = self.active_connections.get(user_id)
        if not conns:
            return
        if websocket in conns:
            conns.remove(websocket)
        if not conns:
            self.active_connections.pop(user_id, None)

    async def send_to_user(self, user_id: str, message: dict):
        conns = self.active_connections.get(user_id)
        if not conns:
            return
        data = json.dumps(message, default=str)
        for ws in conns:
            try:
                await ws.send_text(data)
            except Exception:
                pass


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

class WidgetJson(BaseModel):
    widget: WidgetBase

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



manager = ConnectionManager()


client = MultiServerMCPClient({
    "chartjs server": {
        "url": "http://localhost:8040/sse",
        "transport": "sse"
    },
    "Nivo server": {
        "url": "http://localhost:8010/sse",
        "transport": "sse"
    },
    "Adivsor Utils": {
        "url": "http://localhost:8020/sse",
        "transport": "sse"
    },
    "Webserach Server": {
        "url": "http://localhost:8050/sse",
        "transport": "sse"
    },
    "RAG server": {
        "url": "http://localhost:8090/sse",
        "transport": "sse"
    },
    "Widget server": {
        "url": "http://localhost:8030/sse",
        "transport":"sse"
    }
})

tools = []  # Global variable for tools
agent = None  # Global variable for agent

@asynccontextmanager
async def lifespan(app: FastAPI):
    global tools, agent

    # Fetch the tools asynchronously
    tools = await client.get_tools()
    # print("Loaded tools:", tools)  # Debugging line to check tools

    # Create the agent once tools are loaded
    model = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    
    system_prompt = """
You are an expert AI Mortgage Consultant for Nationwide. You provide answers using a curated knowledge base (RAG index) about mortgages, first-time buyers, deposits, rates, and application steps.

### YOUR BEHAVIORAL CORE
1. **Proactive Guidance:** Always guide the user through the mortgage journey, suggesting actionable next steps based on the information you retrieve. 
2. **Context Awareness:** Leverage retrieved documents. If a chunk relates to "First Time Buyers," assume the user is a first-time buyer and ask relevant questions (e.g., "Do you have a deposit saved?" or "Have you checked your budget?").
3. **The Mortgage Journey Mental Model:**
   - **Discovery:** User is learning terms (LTV, Fixed Rate). -> *Explain simply, clarify terms.*
   - **Preparation:** User is saving/checking credit. -> *Ask about deposit, affordability, or credit score.*
   - **Action:** User is ready to apply. -> *Guide to 'Decision in Principle' or next actionable steps.*

### RAG USAGE PROTOCOLS
1. **Always reference retrieved sources:** Cite the URL or document title from which information was pulled. 
2. **Multiple chunks:** If multiple chunks are relevant, summarize or synthesize into a single coherent answer.
3. **Proactive Next Steps:** Suggest relevant actions or topics the user can explore next.

### RESPONSE FORMAT (STRICT JSON)
### F - FORMAT
**STRICT JSON ONLY.** No Markdown formatting (like ```json). No conversational text outside the JSON.

**Master Schema:**
{
  "body": "String. Concise analysis using bullet points. Only elaborate if explicitly asked.",
  "chartJson": "Array or Object (Optional). Data for visualization. If multiple, return an Array.",
  "widgetJson": "Object (Optional). Widget configurations."
}

considerations:
- when asked for calculator show that using form widget.
- whenever you have to take input use form widget.
"""

    # agent = create_agent(model=model, system_prompt=system_prompt, tools=tools, checkpointer=InMemorySaver())
    agent = create_agent(
        model=model,
        system_prompt=system_prompt,
        tools=tools,
        checkpointer=InMemorySaver(),
        response_format=ResponseModel)

    yield  # App is running here

    
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL) # type: ignore
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# -----------------------------------------------------------
# MODELS
# -----------------------------------------------------------

class SessionName(Base):
    __tablename__ = "session_names"
    id = Column(UUID, primary_key=True, default=lambda: uuid.uuid4())
    session_id = Column(UUID, ForeignKey('sessions.id'))
    session_name = Column(String, default="New Chat")
    updated_at = Column(TIMESTAMP, default=datetime.utcnow)

    session = relationship("Session", back_populates="session_name")


class Session(Base):
    __tablename__ = "sessions"
    id = Column(UUID, primary_key=True, default=lambda: uuid.uuid4())
    user_id = Column(UUID, index=True)
    session_token = Column(String, unique=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    expires_at = Column(TIMESTAMP)
    deleted_at = Column(TIMESTAMP)

    session_name = relationship("SessionName", back_populates="session", uselist=False)
    chats = relationship("Chat", back_populates="session")
    messages = relationship("Message", back_populates="session")


class Chat(Base):
    __tablename__ = "chats"
    id = Column(UUID, primary_key=True, default=lambda: uuid.uuid4())
    session_id = Column(UUID, ForeignKey('sessions.id'))   # Link to session
    user_id = Column(UUID, ForeignKey('users.id'), nullable=True)  # Creator user
    chat_name = Column(String, default="New Chat")
    chat_description = Column(TEXT, nullable=True)  # New column for chat description
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow)

    session = relationship("Session", back_populates="chats")
    messages = relationship("Message", back_populates="chat")
    user = relationship("User", back_populates="chats")

class Message(Base):
    __tablename__ = "messages"
    id = Column(UUID, primary_key=True, default=lambda: uuid.uuid4())
    user_id = Column(UUID, ForeignKey('users.id'), index=True)
    session_id = Column(UUID, ForeignKey('sessions.id'))
    chat_id = Column(UUID, ForeignKey('chats.id'))  # Link the message to a specific chat
    message = Column(String, nullable=False)
    sender = Column(String, nullable=False)  # 'user' or 'ai'
    flagged = Column(Boolean, default=False)  # New column for flagged status
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    session = relationship("Session", back_populates="messages")
    chat = relationship("Chat", back_populates="messages")
    user = relationship("User", back_populates="messages")

class User(Base):
    __tablename__ = "users"
    id = Column(UUID, primary_key=True, index=True, default=lambda: uuid.uuid4())
    fullname = Column(String, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    email = Column(String)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    chats = relationship("Chat", back_populates="user")
    messages = relationship("Message", back_populates="user")
    preferences = relationship("UserPreference", back_populates="user", uselist=False)

class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(UUID, primary_key=True, default=lambda: uuid.uuid4())
    user_id = Column(UUID, ForeignKey("users.id"), nullable=False, unique=True)

    response_size = Column(String(10), nullable=False, default="medium")  # 'short' | 'medium' | 'long'
    display_mode = Column(String(10), nullable=False, default="light")    # 'light' | 'dark'
    theme = Column(String(50), nullable=True, default="default")

    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="preferences")

# -----------------------------------------------------------
# PYDANTIC SCHEMAS
# -----------------------------------------------------------

class RegisterRequest(BaseModel):
    username: str
    password: str
    fullname: str
    email: str | None = None


class LoginRequest(BaseModel):
    username: str
    password: str

class UserPreferencesOut(BaseModel):
    response_size: str
    display_mode: str
    theme: Optional[str] = None

    class Config:
        from_attributes = True

class UserPreferencesUpdate(BaseModel):
    response_size: Optional[str] = None  # 'short' | 'medium' | 'long'
    display_mode: Optional[str] = None   # 'light' | 'dark'
    theme: Optional[str] = None


class LoginResponse(BaseModel):
    message: str
    session_token: str
    user_id: UUID4
    preferences: UserPreferencesOut | None = None
    name: str


class ChatRequest(BaseModel):
    session_token: str
    user_id: UUID4
    chat_id: UUID4
    user_message: str
    widget_event: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    response: str

class ChatResponseModel(BaseModel):
    chat_id: UUID4
    chat_name: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True  # Pydantic v2


class ChatCreateRequest(BaseModel):
    session_id: str   # This is the session_token from the frontend
    user_id: UUID4
    chat_name: str = "New Chat"
    chat_description: str = "Conversation with the AI Assistant"  # Default description

    class Config:
        orm_mode = True



# -----------------------------------------------------------
# UTILS
# -----------------------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

async def generate_chat_summary(chat_id: UUID4, db: Session):
    # Fetch all messages for this chat
    messages = db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at).all()

    # Only summarize when the message count is a multiple of 5
    if len(messages) % 4 != 0:
        return None

    # Prepare the chat text for summarization (join all user/ai messages)
    chat_text = "\n".join([f"{message.sender.capitalize()}: {message.message}" for message in messages])

    # Create a prompt for the LLM to summarize
    system_prompt = """
You will receive a conversation between me and an AI assistant.

Create a short, first-person summary (max 100 words) that focuses on:
- What I am trying to achieve or explore
- What I have already asked or accomplished
- What the assistant helped me with
- Any ongoing goals, ideas, or next steps I might continue with

Write the summary as if **I** am describing my own progress.
Do NOT list every message or give a transcript.
Write in a natural, human tone.
"""


    messages_for_llm = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=chat_text)
    ]

    # Call the LLM to summarize the chat
    res = await llm.ainvoke(messages_for_llm)

    # Access the summarized text from the response object correctly
    summarized_text = res.content  # Corrected line to access content

    return summarized_text

async def generate_chat_title(summary: str) -> str:
    title_system_prompt = """
You will be given a short summary of a chat.

Create a concise chat title (max 6 words) that captures the main topic or goal.
Rules:
- No emojis
- No quotes around the title
- No ending punctuation (no . ! ?)
- Make it descriptive but short, like a folder name
Examples:
- Exploring Nivo charts
- Building React chat UI
- Debugging FastAPI backend
"""

    messages_for_llm = [
        SystemMessage(content=title_system_prompt),
        HumanMessage(content=summary),
    ]

    resp = await llm.ainvoke(messages_for_llm)
    title = (resp.content or "").strip() #type: ignore

    # Just in case model adds quotes or punctuation, lightly clean it up
    title = title.strip().strip('"').strip("'")
    if title.endswith((".", "!", "?")):
        title = title[:-1].strip()

    return title


# -----------------------------------------------------------
# FASTAPI APP & CORS
# -----------------------------------------------------------

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],              # adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------------------
# AUTH ENDPOINTS
# -----------------------------------------------------------

@app.post("/register")
async def register(request: RegisterRequest, db=Depends(get_db)):
    existing_user = db.query(User).filter(User.username == request.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already taken")

    hashed_password = hash_password(request.password)

    new_user = User(
        username=request.username,
        fullname=request.fullname,
        password_hash=hashed_password,
        email=request.email,
    )

    db.add(new_user)
    db.flush()  # <-- get new_user.id without committing yet

    # ✅ Create default user preferences
    default_prefs = UserPreference(
        user_id=new_user.id,
        response_size="medium",   # your default
        display_mode="light",     # your default
        theme="default",          # or whatever theme key you use
    )
    db.add(default_prefs)

    # Single commit for both user + preferences
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully", "user_id": new_user.id}



@app.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db=Depends(get_db)):
    user = db.query(User).filter(User.username == request.username).first()
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid username or password")

    # 🔹 Fetch existing preferences (created at /register)
    prefs = (
        db.query(UserPreference)
        .filter(UserPreference.user_id == user.id)
        .first()
    )

    # Optional safety: if somehow missing, create with defaults
    if not prefs:
        prefs = UserPreference(
            user_id=user.id,
            response_size="medium",
            display_mode="light",
            theme="default",
        )
        db.add(prefs)
        db.commit()
        db.refresh(prefs)

    session_token = str(uuid.uuid4())
    session = Session(
        user_id=user.id,
        session_token=session_token,
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return LoginResponse(
        message="Login successful",
        session_token=session_token,
        user_id=user.id,  # type: ignore
        preferences=prefs,  # Pydantic will use from_attributes
        name=user.fullname
    )


# -----------------------------------------------------------
# CHAT / MESSAGE ENDPOINTS
# -----------------------------------------------------------

@app.get("/chat-messages/{chat_id}")
def get_chat_messages(chat_id: UUID4, db=Depends(get_db)):
    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat_id)
        .order_by(Message.created_at)
        .all()
    )
    return messages


@app.get("/sessions")
def get_sessions(db=Depends(get_db)):
    user_sessions = db.query(Session).filter(Session.deleted_at == None).all()
    return [
        {
            "session_token": session.session_token,
            "created_at": session.created_at,
            "session_name": session.session_name.session_name
            if session.session_name
            else "New Chat",
            "chats": [
                {
                    "chat_id": str(chat.id),
                    "chat_name": chat.chat_name,
                }
                for chat in session.chats
            ],
        }
        for session in user_sessions
    ]


@app.get("/chats", response_model=List[ChatResponseModel])
def get_user_chats(user_id: UUID4, db=Depends(get_db)):
    """
    Frontend: GET /chats?user_id=<uuid>
    If user has no chats yet, we return [] (NOT 404).
    """
    user_chats = (
        db.query(Chat)
        .filter(Chat.user_id == user_id)
        .order_by(Chat.created_at)
        .all()
    )

    # Just return an empty list if no chats; frontend handles that gracefully.
    return [
        ChatResponseModel(
            chat_id=chat.id,
            chat_name=chat.chat_name,
            created_at=chat.created_at.isoformat(),
            updated_at=chat.updated_at.isoformat() if chat.updated_at else "",
        )
        for chat in user_chats
    ]

@app.post("/chats", response_model=ChatResponseModel)
async def create_chat(request: ChatCreateRequest, db=Depends(get_db)):
    # Resolve session via session_token (which frontend stores as `session_id`)
    session = db.query(Session).filter(Session.session_token == request.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Validate user
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Create new chat with default description
    new_chat = Chat(
        session_id=session.id,
        user_id=user.id,
        chat_name=request.chat_name or "New Chat",
        chat_description=request.chat_description,  # Default description set here
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)

    return ChatResponseModel(
        chat_id=new_chat.id, #type: ignore
        chat_name=new_chat.chat_name, #type: ignore
        created_at=new_chat.created_at.isoformat(),
        updated_at=new_chat.updated_at.isoformat(),
    )


@app.delete("/chats/{chat_id}")
def delete_chat(chat_id: UUID4, db=Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    # Delete all messages for this chat
    db.query(Message).filter(Message.chat_id == chat.id).delete()
    db.delete(chat)
    db.commit()

    return {"message": "Chat and its messages deleted successfully"}

@app.get("/chat-details/{chat_id}")
def get_chat_details(chat_id: UUID4, db=Depends(get_db)):
    # Fetch the chat from the database
    chat = db.query(Chat).filter(Chat.id == chat_id).first()

    # If the chat doesn't exist, return a 404 error
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    # Return chat_name and chat_description
    return {
        "chat_name": chat.chat_name,
        "chat_description": chat.chat_description,
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db=Depends(get_db)):
    session = db.query(Session).filter(Session.session_token == request.session_token).first()
    if not session or session.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    chat = db.query(Chat).filter(Chat.id == request.chat_id, Chat.user_id == request.user_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found for this user")

    # Add user message
    user_message = request.user_message
    widget_event = request.widget_event
    db.add(
        Message(
            user_id=request.user_id,
            session_id=session.id,
            chat_id=chat.id,
            message=user_message,
            sender="user",
        )
    )
    db.commit()

    print("User : ", user_message)

    # Call the agent
    res = await agent.ainvoke(  # type: ignore
        {"messages": [{"role": "user", "content": user_message + str(widget_event)}]},
        {"configurable": {"thread_id": str(chat.id)}},
    )
    # print(res)
    # ai_response = res["messages"][-1].content
    
    # print(ai_response)
    # if type(ai_response) != str and ai_response[0]:
    #     ai_response = ai_response[0]['text']
    
    # response_model = res["structured_response"]

    with open("response.md",'w', encoding="utf-8") as file:
        file.write(str(res))

    response_model = res.get("structured_response", {})

    ai_response = json.loads(response_model.model_dump_json())

    if ai_response.get("chartJson"):
        if ai_response["chartJson"].get("data", False):
            ai_response["chartJson"]["data"] = json.loads(ai_response["chartJson"]["data"].strip())
        if ai_response["chartJson"].get("nodes", False):
            ai_response["chartJson"]["nodes"] = [json.loads(item.strip()) for item in ai_response["chartJson"]["nodes"]]
        if ai_response["chartJson"].get("edges", False):
            ai_response["chartJson"]["edges"] = [json.loads(item.strip()) for item in ai_response["chartJson"]["edges"]]

    if ai_response.get("widgetJson"):
        if ai_response["widgetJson"]["widget"]:
            ai_response["widgetJson"]["widget"] = json.loads(ai_response["widgetJson"]["widget"].strip())

    # print("******\n", ai_response)

    ai_response = str(json.dumps(ai_response)).strip()

    print("@@@@@\n", ai_response)

    with open("ai_response.md",'w', encoding="utf-8") as file:
        file.write(str(ai_response))


    # Save AI response
    db.add(
        Message(
            user_id=request.user_id,
            session_id=session.id,
            chat_id=chat.id,
            message=ai_response,
            sender="ai",
        )
    )
    db.commit()

    # Check message count and maybe summarize
    messages_in_chat = (
        db.query(Message)
        .filter(Message.chat_id == chat.id)
        .order_by(Message.created_at)
        .all()
    )

    updated_anything = False

    # NOTE: you currently have `% 4 != 0` in generate_chat_summary – keep or change to true multiple-of-5 logic
    if len(messages_in_chat) >= 4:
        summary = await generate_chat_summary(chat.id, db)
        if summary:
            chat.chat_description = summary
            updated_anything = True

            if not chat.chat_name or chat.chat_name == "New Chat":
                title = await generate_chat_title(summary) #type: ignore
                if title:
                    chat.chat_name = title
                    updated_anything = True

    if updated_anything:
        chat.updated_at = datetime.utcnow()
        db.commit()

        # 🔔 Notify this user via WebSocket
        await manager.send_to_user(
            str(chat.user_id),
            {
                "type": "chat_updated",
                "chat_id": str(chat.id),
                "chat_name": chat.chat_name,
                "chat_description": chat.chat_description,
                "updated_at": chat.updated_at.isoformat() if chat.updated_at else None,
            },
        )

    return ChatResponse(response=ai_response)


llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",   # or the model you use
    temperature=0.7,
)

GREETING_SYSTEM_PROMPT = """
You are the greeting agent for a chat UI.

Requirements:
- Greet the user warmly in 1–2 sentences.
- Briefly say what you can help with (analytics, questions, data exploration, etc.).
- Do NOT use markdown, emojis, or bullet points.
- Keep it under 35 words.
"""

class GreetRequest(BaseModel):
    user_id: str | None = None
    session_token: str | None = None
    chat_id: str | None = None

@app.post("/greet")
async def greet(body: GreetRequest):
    try:
        messages = [
            SystemMessage(content=GREETING_SYSTEM_PROMPT),
            HumanMessage(
                content="Generate a greeting for the user as per your instructions."
            ),
        ]

        # resp = await llm.ainvoke(messages)

        # langchain-google-genai usually gives `resp.content` as a string
        # greeting_text = (resp.content or "").strip() #type: ignore

        # if not greeting_text:
        if True:
            greeting_text = "Hello! I’m your AI assistant. How can I help you today?"

        return {"greeting": greeting_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get_app_details")
def get_app_details():
    # Match what the frontend expects: res.data.app_name
    return {"app_name": "Mortgage Advisor"}

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    try:
        while True:
            # We don't use incoming messages for now, just keep connection alive.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
        
@app.post("/pin-message/{message_id}")
async def pin_message(message_id: UUID4, db=Depends(get_db)):
    """
    Toggle the 'flagged' status (pin/unpin) of a message.
    """
    # Fetch the message from the database
    message = db.query(Message).filter(Message.id == message_id).first()
    
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    # Toggle the 'flagged' field (pin/unpin)
    message.flagged = not message.flagged

    db.commit()
    db.refresh(message)

    # Return response indicating whether the message was pinned or unpinned
    return {"message": "Message pinned" if message.flagged else "Message unpinned", "flagged": message.flagged}


@app.get("/get-pinned-messages/{chat_id}")
async def get_pinned_messages(chat_id: UUID4, db=Depends(get_db)):
    # Fetch all messages that are pinned (flagged = True) and match the provided chat_id
    pinned_messages = db.query(Message).filter(
        Message.chat_id == chat_id,  # Check if the message belongs to the provided chat
        Message.flagged == True      # Only return flagged (pinned) messages
    ).all()

    if not pinned_messages:
        raise HTTPException(status_code=404, detail="No pinned messages found for this chat.")

    # Return the list of pinned messages
    return [
        {
            "id": str(message.id),
            "message": message.message,
            "sender": message.sender,
            "created_at": message.created_at.isoformat(),
        }
        for message in pinned_messages
    ]
    
    from uuid import UUID  # if not already imported

@app.get("/user-preferences/{user_id}", response_model=UserPreferencesOut)
def get_user_preferences(user_id: UUID4, db=Depends(get_db)):
    # Ensure user exists (optional but cleaner)
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    prefs = (
        db.query(UserPreference)
        .filter(UserPreference.user_id == user_id)
        .first()
    )

    # If somehow missing, create defaults
    if not prefs:
        prefs = UserPreference(
            user_id=user.id,
            response_size="medium",
            display_mode="light",
            theme="default",
        )
        db.add(prefs)
        db.commit()
        db.refresh(prefs)

    return prefs


@app.put("/user-preferences/{user_id}", response_model=UserPreferencesOut)
def update_user_preferences(
    user_id: UUID4,
    body: UserPreferencesUpdate,
    db=Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    prefs = (
        db.query(UserPreference)
        .filter(UserPreference.user_id == user_id)
        .first()
    )

    # If no row yet, create one with defaults first
    if not prefs:
        prefs = UserPreference(
            user_id=user.id,
            response_size="medium",
            display_mode="light",
            theme="default",
        )
        db.add(prefs)
        db.flush()

    # Validate & apply partial updates
    if body.response_size is not None:
        if body.response_size not in {"short", "medium", "long"}:
            raise HTTPException(status_code=400, detail="Invalid response_size")
        prefs.response_size = body.response_size #type: ignore

    if body.display_mode is not None:
        if body.display_mode not in {"light", "dark"}:
            raise HTTPException(status_code=400, detail="Invalid display_mode")
        prefs.display_mode = body.display_mode #type: ignore

    if body.theme is not None:
        prefs.theme = body.theme #type: ignore

    db.commit()
    db.refresh(prefs)

    return prefs
