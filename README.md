# 🎵 ConcertCompass

A web app for discovering and saving live music events near you, built with Flask and powered by the Ticketmaster API.

## Features

- 🔍 **Search concerts** by city using the Ticketmaster Discovery API
- 🔐 **User authentication** — sign up, log in, and log out via Supabase Auth
- 💾 **Save concerts** to your personal profile
- 📍 **Google Maps links** for every venue
- 💰 **Price ranges** displayed on each event card

## Tech Stack

- **Backend:** Python, Flask
- **Auth & Database:** Supabase (PostgreSQL + Auth)
- **API:** Ticketmaster Discovery API
- **Frontend:** Jinja2 templates, custom CSS

## Getting Started

### Prerequisites
- Python 3.8+
- A [Supabase](https://supabase.com) account and project
- A [Ticketmaster Developer](https://developer.ticketmaster.com) API key

### Installation

1. Clone the repository
```bash
   git clone https://github.com/prernasumesh/ConcertCompass.git
   cd ConcertCompass
```

2. Create and activate a virtual environment
```bash
   python -m venv venv
   source venv/bin/activate
```

3. Install dependencies
```bash
   pip install flask supabase python-dotenv requests
```

4. Create a `.env` file in the root directory
```
   SUPABASE_URL=your_supabase_url
   SUPABASE_KEY=your_supabase_anon_key
   TICKETMASTER_API_KEY=your_ticketmaster_api_key
```

5. Run the app
```bash
   python app.py
```

6. Open your browser and go to `http://127.0.0.1:5000`

## Database Setup

In your Supabase SQL editor, run:
```sql
CREATE TABLE saved_concerts (
  id uuid DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id uuid REFERENCES auth.users(id),
  event_id text NOT NULL,
  event_name text,
  event_date text,
  venue_name text,
  created_at timestamp DEFAULT now()
);

ALTER TABLE saved_concerts ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage their own concerts"
ON saved_concerts FOR ALL
USING (auth.uid() = user_id)
WITH CHECK (auth.uid() = user_id);
```

## Project Structure
```
ConcertCompass/
├── app.py                  # Flask routes and app logic
├── static/
│   └── style.css           # Styles
├── templates/
│   ├── base.html           # Shared layout
│   ├── home.html           # Search page
│   ├── results.html        # Concert results
│   ├── login.html          # Login page
│   ├── signup.html         # Signup page
│   └── my_concerts.html    # Saved concerts
├── .env                    # API keys (not committed)
├── .gitignore
└── README.md
```
