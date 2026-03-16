from flask import Flask, render_template, request, redirect, url_for, flash, session
import requests
import os
from supabase import create_client, Client
from dotenv import load_dotenv

#Helps load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24) #Sets a secret key for the Flask sessions


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase URL and Key must be set as environment variables.")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

#Function that gets concert data from the Ticketmaster API
def get_concerts(city):
    url = "https://app.ticketmaster.com/discovery/v2/events.json"
    params = {
        "apikey": os.getenv("TICKETMASTER_API_KEY"),
        "city": city,
        "classificationName": "music",
        "size": 10
    }
    response = requests.get(url, params=params) #Makes the request to the API
    data = response.json() #Converts the response into a python dictionary

    #Checks if the API response contains event data
    if "_embedded" in data:
        return data["_embedded"]["events"] #Returns the list of events found
    else:
        return [] # Returns an empty list

@app.route("/")
def home():
    return render_template("home.html", user=session.get('user')) #Returns the template and passes the users session data to the template 

@app.route("/concerts", methods=["POST"])
def concerts():
    city = request.form["city"] #Gets the value of the city input field from the submitted form
    events = get_concerts(city) 
    return render_template("results.html", events=events, city=city, user=session.get('user'))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        try:
            res = supabase.auth.sign_up( #Calls supabase to register a new user
                {
                    "email": email,
                    "password": password,
                }
            )
            if res.user:
                flash("Account created successfully! Please check your email for a verification link.", "success")
                return redirect(url_for("login"))
            elif res.session:
                 session['user'] = res.user.dict() #Stores user details in the Flask session
                 flash("Account created and logged in!", "success")
                 return redirect(url_for("home"))
            else:
                flash(f"Error creating account: {res.json()}", "danger")
        except Exception as e:
            flash(f"An error occurred: {e}", "danger")
    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        try:
            res = supabase.auth.sign_in_with_password( #Calls supabase to authenticate the user
                {
                    "email": email,
                    "password": password,
                }
            )
            if res.user: #User object is returned
                session['user'] = res.user.dict() #Stores user details in the session
                flash("Logged in successfully!", "success")
                return redirect(url_for("home"))
            else:
                flash("Invalid email or password.", "danger")
        except Exception as e:
            flash(f"An error occurred: {e}", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    try:
        supabase.auth.sign_out() #Calls supabase to sign out
        session.pop('user', None) #Removes the user data from the flask session
        flash("Logged out successfully.", "info")
    except Exception as e:
        flash(f"Error logging out: {e}", "danger")
    return redirect(url_for("home"))

#Routes to save a concert to the user's profile
#<event_id> - captures the concert ID
@app.route("/save_concert/<event_id>", methods=["POST"])
def save_concert(event_id):
    if 'user' not in session: #checks if the user is logged in
        flash("You need to be logged in to save concerts.", "warning")
        return redirect(url_for("login"))

    user_id = session['user']['id']
    event_name = request.form.get('event_name')
    event_date = request.form.get('event_date')
    venue_name = request.form.get('venue_name')

    #Checks if all details were provided
    if not all([event_name, event_date, venue_name]):
        flash("Missing concert details for saving.", "danger")
        return redirect(request.referrer or url_for("home"))

    try:
        #checks if the concert is already saved in the supabase
        existing_save = supabase.from_('saved_concerts').select('*').eq('user_id', user_id).eq('event_id', event_id).execute()
        if existing_save.data:
            flash("This concert is already saved!", "info")
            return redirect(url_for("my_concerts"))

        #Inserts the concert details into the saved_concerts table in Supabase
        data, count = supabase.from_('saved_concerts').insert({
            "user_id": user_id,
            "event_id": event_id,
            "event_name": event_name,
            "event_date": event_date,
            "venue_name": venue_name
        }).execute()

        if data:
            flash("Concert saved successfully!", "success")
            return redirect(url_for("my_concerts"))
        else:
            flash("Failed to save concert.", "danger")
    except Exception as e:
        flash(f"An error occurred while saving: {e}", "danger")

    return redirect(url_for("my_concerts"))

@app.route("/my_concerts")
def my_concerts():
    if 'user' not in session:
        flash("You need to be logged in to view your saved concerts.", "warning")
        return redirect(url_for("login"))

    user_id = session['user']['id']
    try:
        response = supabase.from_('saved_concerts').select('*').eq('user_id', user_id).execute() #Fetches all the saved concerts from the supabase
        saved_events = response.data
        return render_template("my_concerts.html", saved_events=saved_events, user=session.get('user'))
    except Exception as e:
        flash(f"Error fetching saved concerts: {e}", "danger")
        return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True) 