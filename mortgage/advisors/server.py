import os
import json
import time
import uuid
import requests
import numpy as np
import pandas as pd
import logging as logg
from typing import List, Optional
from datetime import datetime, timedelta
from mcp.server.fastmcp import FastMCP
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from dotenv import load_dotenv

# --- Helper function for Slot Computation (Included here to ensure compatibility) ---
def _compute_slots(advisor_name, date_obj, bookings_df):
    """
    Generates available 30-minute slots for a given advisor and date (9 AM to 5 PM),
    removing slots that are already booked.
    """
    start_hour = 9
    end_hour = 17
    interval_minutes = 30
    
    # Generate all theoretical slots for the day
    possible_slots = []
    current_time = datetime.combine(date_obj, datetime.min.time()).replace(hour=start_hour)
    end_time = datetime.combine(date_obj, datetime.min.time()).replace(hour=end_hour)
    
    while current_time < end_time:
        possible_slots.append(current_time.strftime('%H:%M'))
        current_time += timedelta(minutes=interval_minutes)
        
    # Filter out booked slots
    date_str = date_obj.strftime('%Y-%m-%d')
    
    # Filter bookings for this advisor on this date
    # We exclude cancelled bookings
    advisor_bookings = bookings_df[
        (bookings_df['advisor_name'] == advisor_name) & 
        (bookings_df['appointment_date'] == date_str) &
        (bookings_df['appointment_status'] != 'cancelled')
    ]
    
    booked_times = advisor_bookings['appointment_time'].tolist()
    
    # Return only slots that are NOT in booked_times
    available_slots = [slot for slot in possible_slots if slot not in booked_times]
    return available_slots

# --- Configuration & Setup ---

load_dotenv()

# Creating model
model = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        temperature=0,
        max_tokens=None,
        timeout=None,
        max_retries=2,
)

# Creating the MCP Server
mcp = FastMCP("Nationwide Mortgage Assistant", port=8020, host="127.0.0.1")

# Logging configuration
# Ensure the logs directory exists
log_dir = "logs"
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

log_filename = os.path.join(log_dir, f"server_log_{int(time.time())}.log")
logg.basicConfig(filename=log_filename, level=logg.DEBUG, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

# --- Data Loading ---

ADVISOR_FILE = 'advisors_nationwide.csv'
BOOKINGS_FILE = 'advisor_bookings.csv'

try:
    ADVISOR_DF = pd.read_csv(ADVISOR_FILE)
    # Ensure FCA_FRN is string to prevent matching errors
    ADVISOR_DF['FCA_FRN'] = ADVISOR_DF['FCA_FRN'].astype(str)
    print(f"✅ {ADVISOR_FILE} loaded successfully.")
except FileNotFoundError:
    print(f"❌ Error: '{ADVISOR_FILE}' not found.")
    ADVISOR_DF = pd.DataFrame()

try:
    BOOKINGS_DF = pd.read_csv(BOOKINGS_FILE)
    BOOKINGS_DF['appointment_date'] = pd.to_datetime(BOOKINGS_DF['appointment_date'], errors='coerce')
    # Ensure IDs are strings
    BOOKINGS_DF['advisor_id'] = BOOKINGS_DF['advisor_id'].astype(str)
    print(f"✅ {BOOKINGS_FILE} loaded successfully.")
except FileNotFoundError:
    print(f"❌ Error: '{BOOKINGS_FILE}' not found.")
    BOOKINGS_DF = pd.DataFrame()


# --- MCP Tools ---

@mcp.tool(description="""
    Searches the Nationwide advisor catalogue based on specific criteria.
    Args:
        city: The city to search (e.g., 'London', 'Bristol').
        services_offered: A list of specific mortgage services (e.g., ['First Time Buyer Mortgages', 'Helping Hand Mortgages']).
        languages: A list of languages (e.g., ['Urdu', 'Welsh']).
        min_experience: Minimum years of experience.
    Returns:
        JSON string of matching advisors.
""")
def find_advisors(
    city: Optional[str] = None,
    services_offered: Optional[List[str]] = None,
    languages: Optional[List[str]] = None,
    min_experience: Optional[int] = None
) -> str:
    if ADVISOR_DF.empty:
        return json.dumps({"status": "error", "message": "Advisor data not loaded."})

    filtered_df = ADVISOR_DF.copy()

    # Filter by City
    if city:
        filtered_df = filtered_df[filtered_df['City'].str.contains(city, case=False, na=False)]

    # Filter by Services (Handling split columns: Services Offered/0 to /4)
    if services_offered:
        for service in services_offered:
            # Create a boolean mask: True if the service exists in ANY of the service columns
            service_mask = pd.DataFrame([
                filtered_df[f'Services Offered/{i}'].str.contains(service, case=False, na=False)
                for i in range(5) # We know there are max 5 service columns
            ]).any(axis=0)
            
            filtered_df = filtered_df[service_mask]

    # Filter by Languages (Handling split columns: Languages/0 to /1)
    if languages:
        for lang in languages:
            lang_mask = pd.DataFrame([
                filtered_df[f'Languages/{i}'].str.contains(lang, case=False, na=False)
                for i in range(2) 
            ]).any(axis=0)
            filtered_df = filtered_df[lang_mask]

    # Filter by Experience
    if min_experience is not None:
        filtered_df = filtered_df[filtered_df['Years of Experience'] >= min_experience]

    if filtered_df.empty:
        return json.dumps({"status": "not_found", "message": "No advisors found matching criteria."})
    
    # Convert to JSON
    # We only select relevant columns to keep context size manageable
    cols_to_return = ['Full Name', 'FCA_FRN', 'City', 'About', 'Contact Email']
    # Add service columns back in for context
    cols_to_return.extend([f'Services Offered/{i}' for i in range(5)])
    
    return filtered_df.to_json(orient='records')


@mcp.tool(description="Returns a list of all unique cities where Nationwide advisors are available.")
def get_available_cities() -> str:
    if ADVISOR_DF.empty:
        return json.dumps({"status": "error", "message": "Advisor data not loaded."})
    unique_cities = ADVISOR_DF['City'].dropna().unique().tolist()
    return json.dumps({"available_cities": unique_cities})


@mcp.tool(description="Provides analytics on booking trends (popular times, busiest advisors, ratings).")
def get_booking_analytics() -> str:
    logg.info("tool: get_booking_analytics")
    if BOOKINGS_DF.empty:
        return json.dumps({"message": "Not enough booking data."})

    try:
        bookings_df = BOOKINGS_DF.copy()
        bookings_df['appointment_date'] = pd.to_datetime(bookings_df['appointment_date'])
        
        # Create datetime column
        bookings_df['appointment_datetime'] = pd.to_datetime(
            bookings_df['appointment_date'].dt.strftime('%Y-%m-%d') + ' ' + bookings_df['appointment_time']
        )
        
        # Stats
        busiest_advisor = bookings_df['advisor_name'].mode()[0]
        popular_day = bookings_df['appointment_datetime'].dt.day_name().mode()[0]
        popular_hour = bookings_df['appointment_datetime'].dt.hour.mode()[0]
        
        # Top 3 Advisors
        top_3_advisors = bookings_df['advisor_name'].value_counts().head(3).to_dict()
        
        # Average Ratings
        # Convert rating to numeric, coerce errors
        bookings_df['rating'] = pd.to_numeric(bookings_df['rating'], errors='coerce')
        advisor_ratings = bookings_df.dropna(subset=['rating']).groupby('advisor_name')['rating'].mean().round(2).to_dict()
        
        # Most Booked City (Need to join with Advisor DF)
        if not ADVISOR_DF.empty:
            # Map advisor names to cities (FCA_FRN is cleaner but names work for this scale)
            merged_df = pd.merge(bookings_df, ADVISOR_DF[['FCA_FRN', 'City']], left_on='advisor_id', right_on='FCA_FRN', how='left')
            most_booked_city = merged_df['City'].mode()[0] if not merged_df['City'].isna().all() else "Unknown"
        else:
            most_booked_city = "N/A"
        
        analytics = {
            "busiest_advisor": busiest_advisor,
            "top_3_advisors": top_3_advisors,
            "most_popular_day": popular_day,
            "most_popular_time": f"{popular_hour}:00",
            "advisor_ratings": advisor_ratings,
            "most_booked_city": most_booked_city,
            "total_bookings": len(bookings_df)
        }
        return json.dumps({"status": "success", "analytics": analytics})

    except Exception as e:
        return json.dumps({"status": "error", "message": f"Analytics error: {e}"})


@mcp.tool(description="Returns available 30-min slots for advisors in a date range.")
def get_available_slots(advisor_names: List[str], start_date: str, end_date: Optional[str] = None) -> str:
    logg.info("tool: get_available_slots")
    try:
        start_dt = pd.to_datetime(start_date)
        end_dt = pd.to_datetime(end_date) if end_date else start_dt
        dates = pd.date_range(start=start_dt, end=end_dt)
        
        results = {}
        for name in advisor_names:
            advisor_schedule = []
            for date in dates:
                # Calculate slots using the internal function
                slots = _compute_slots(name, date, BOOKINGS_DF)
                if slots:
                    advisor_schedule.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "slots": slots
                    })
            if advisor_schedule:
                results[name] = advisor_schedule
        
        if not results:
             return json.dumps({"message": "No available slots found for these parameters."})
        
        return json.dumps({"availability": results})

    except Exception as e:
        return json.dumps({"status": "error", "message": f"Slot error: {e}"})


@mcp.tool(description="Books a mortgage appointment.")
def book_appointment(advisor_name: str, slot: str, user_name: str, service_type: str, duration_minutes: int = 45, booking_type: str = "Video Call") -> str:
    logg.info("tool: book_appointment")
    global BOOKINGS_DF
    
    try:
        booking_dt = datetime.strptime(slot, '%Y-%m-%d at %H:%M')
    except ValueError:
        return json.dumps({"status": "error", "message": "Invalid format. Use 'YYYY-MM-DD at HH:MM'."})

    # Double check availability
    is_booked = BOOKINGS_DF[
        (BOOKINGS_DF['advisor_name'] == advisor_name) &
        (BOOKINGS_DF['appointment_date'] == booking_dt.strftime('%Y-%m-%d')) &
        (BOOKINGS_DF['appointment_time'] == booking_dt.strftime('%H:%M')) &
        (BOOKINGS_DF['appointment_status'] != 'cancelled')
    ]

    if not is_booked.empty:
        return json.dumps({"status": "error", "message": "Slot already taken."})

    # Get Advisor ID
    advisor_row = ADVISOR_DF[ADVISOR_DF['Full Name'] == advisor_name]
    if advisor_row.empty:
        return json.dumps({"status": "error", "message": "Advisor not found."})
    
    advisor_id = advisor_row.iloc[0]['FCA_FRN']

    new_booking = {
        "booking_id": str(uuid.uuid4()),
        "advisor_id": advisor_id,
        "advisor_name": advisor_name,
        "client_name": user_name,
        "appointment_date": booking_dt.strftime('%Y-%m-%d'),
        "appointment_time": booking_dt.strftime('%H:%M'),
        "appointment_status": "scheduled",
        "service_type": service_type, # e.g. "Helping Hand Mortgage"
        "testimony": "",
        "rating": "",
        "duration_minutes": duration_minutes,
        "booking_type": booking_type
    }

    # Update DF and Save
    BOOKINGS_DF = pd.concat([BOOKINGS_DF, pd.DataFrame([new_booking])], ignore_index=True)
    
    # Save to CSV ensuring date format is string
    save_df = BOOKINGS_DF.copy()
    save_df['appointment_date'] = pd.to_datetime(save_df['appointment_date']).dt.strftime('%Y-%m-%d')
    save_df.to_csv(BOOKINGS_FILE, index=False)
    
    return json.dumps({"status": "success", "message": f"Confirmed booking with {advisor_name} for {service_type} on {slot}."})

@mcp.tool(description="Retrieves the list of appointments for a specific customer_name.")
def get_my_appointments(user_name: str) -> str:
    logg.info("tool: get_my_appointments")
    if BOOKINGS_DF.empty:
        return json.dumps({"message": "You have no upcoming appointments."})

    user_bookings_df = BOOKINGS_DF[BOOKINGS_DF['client_name'] == user_name]

    if user_bookings_df.empty:
        return json.dumps({"message": "You have no upcoming appointments."})

    user_bookings = []
    for index, row in user_bookings_df.iterrows():
        user_bookings.append({
            "booking_id": row['booking_id'],
            "advisor": row['advisor_name'],
            "slot": f"{row['appointment_date']} at {row['appointment_time']}",
            "status": row['appointment_status'],
            "booking_type": row['booking_type'],
            "service_type": row['service_type'],
        })

    return json.dumps({"appointments": user_bookings})

if __name__ == "__main__":
    mcp.run(transport="sse")