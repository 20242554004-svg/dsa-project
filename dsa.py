from flask import Flask, request, redirect, url_for, render_template_string
from collections import deque

app = Flask(__name__)

# System settings
TOTAL_TICKETS = 5
bookings = []
waiting_queue = deque()
next_id = 101

# HTML and CSS interface
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <title>Bus Ticket Booking System</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #dbeafe, #ede9fe);
            margin: 0;
            padding: 20px;
            color: #222;
        }

        .container {
            max-width: 850px;
            margin: 20px auto;
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 20px #b8c3d6;
        }

        h1 {
            text-align: center;
            color: #173b67;
        }

        h2 {
            color: #173b67;
            border-bottom: 1px solid #ddd;
            padding-bottom: 8px;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
        }

        .stat {
            background: #eff6ff;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }

        .stat strong {
            display: block;
            font-size: 24px;
            color: #173b67;
        }

        input {
            width: 100%;
            padding: 12px;
            margin: 7px 0;
            border: 1px solid #bbb;
            border-radius: 7px;
            font-size: 15px;
        }

        button {
            padding: 11px 17px;
            background: #173b67;
            color: white;
            border: none;
            border-radius: 7px;
            cursor: pointer;
            margin-top: 5px;
        }

        button:hover {
            background: #2563eb;
        }

        .card {
            background: #f4f7fc;
            border-left: 5px solid #2563eb;
            padding: 13px;
            margin: 10px 0;
            border-radius: 7px;
            overflow-wrap: anywhere;
        }

        .waiting {
            border-left-color: #f59e0b;
        }

        .message {
            background: #dcfce7;
            color: #166534;
            padding: 12px;
            border-radius: 7px;
            margin: 15px 0;
            overflow-wrap: anywhere;
        }

        .empty {
            color: #666;
        }

        @media (max-width: 550px) {
            .stats {
                grid-template-columns: 1fr;
            }

            .container {
                padding: 16px;
            }
        }
    </style>
</head>

<body>

<div class="container">

    <h1>Bus Ticket Booking System</h1>

    <p style="text-align:center">
        Book your journey from one city to another
    </p>

    <div class="stats">

        <div class="stat">
            <strong>{{ total }}</strong>
            Total Seats
        </div>

        <div class="stat">
            <strong>{{ available }}</strong>
            Available Seats
        </div>

        <div class="stat">
            <strong>{{ waiting|length }}</strong>
            Waiting List
        </div>

    </div>

    {% if message %}
        <div class="message">{{ message }}</div>
    {% endif %}

    <h2>Book a Bus Ticket</h2>

    <form action="/book" method="post">

        <input type="text" name="name"
        placeholder="Enter passenger name" required>

        <input type="text" name="source"
        placeholder="From city (e.g. Mumbai)" required>

        <input type="text" name="destination"
        placeholder="To city (e.g. Pune)" required>

        <button type="submit">Book Ticket</button>

    </form>

    <h2>Search Booking</h2>

    <form action="/search" method="get">

        <input type="number" name="booking_id"
        placeholder="Enter booking ID (e.g. 101)" required>

        <button type="submit">Search Booking</button>

    </form>

    <h2>Cancel Ticket</h2>

    <form action="/cancel" method="post">

        <input type="number" name="booking_id"
        placeholder="Enter booking ID" required>

        <button type="submit">Cancel Ticket</button>

    </form>

    <h2>Confirmed Bookings</h2>

    {% for b in bookings %}

        <div class="card">

            <strong>Booking ID:</strong> {{ b.id }}<br>
            <strong>Passenger:</strong> {{ b.name }}<br>
            <strong>From:</strong> {{ b.source }}<br>
            <strong>To:</strong> {{ b.destination }}<br>
            <strong>Status:</strong> Confirmed

        </div>

    {% else %}

        <p class="empty">No confirmed bookings yet.</p>

    {% endfor %}

    <h2>Waiting List (FIFO Queue)</h2>

    {% for b in waiting %}

        <div class="card waiting">

            <strong>Booking ID:</strong> {{ b.id }}<br>
            <strong>Passenger:</strong> {{ b.name }}<br>
            <strong>From:</strong> {{ b.source }}<br>
            <strong>To:</strong> {{ b.destination }}<br>
            <strong>Status:</strong> Waiting

        </div>

    {% else %}

        <p class="empty">
            No passengers in the waiting list.
        </p>

    {% endfor %}

    <p style="text-align:center;color:#666">
        DSA Concepts: List, Queue, FIFO, Linear Search and Sorting
    </p>

</div>

</body>
</html>
"""


# Display home page
def show_home(message=""):

    return render_template_string(
        HTML,
        total=TOTAL_TICKETS,
        available=TOTAL_TICKETS - len(bookings),
        bookings=sorted(bookings, key=lambda b: b["id"]),
        waiting=list(waiting_queue),
        message=message
    )


# Home page route
@app.route("/")
def home():

    return show_home(request.args.get("message", ""))


# Book ticket
@app.route("/book", methods=["POST"])
def book():

    global next_id

    name = request.form.get("name", "").strip()
    source = request.form.get("source", "").strip()
    destination = request.form.get("destination", "").strip()

    if not name or not source or not destination:

        return redirect(url_for(
            "home",
            message="Please fill in all booking fields."
        ))

    if source.casefold() == destination.casefold():

        return redirect(url_for(
            "home",
            message="Starting city and destination must be different."
        ))

    passenger = {
        "id": next_id,
        "name": name,
        "source": source,
        "destination": destination
    }

    next_id += 1

    if len(bookings) < TOTAL_TICKETS:

        bookings.append(passenger)

        message = (
            f"Ticket confirmed! Booking ID: {passenger['id']}. "
            f"{source} to {destination}."
        )

    else:

        waiting_queue.append(passenger)

        message = (
            f"All seats are full. You are on the waiting list. "
            f"Booking ID: {passenger['id']}."
        )

    return redirect(url_for("home", message=message))


# Search booking using linear search
@app.route("/search")
def search():

    booking_id = request.args.get("booking_id", type=int)

    # Search confirmed bookings
    for passenger in bookings:

        if passenger["id"] == booking_id:

            message = (
                f"Booking found: {passenger['name']}, "
                f"{passenger['source']} to {passenger['destination']}. "
                f"Status: Confirmed."
            )

            return redirect(url_for("home", message=message))

    # Search waiting queue
    for passenger in waiting_queue:

        if passenger["id"] == booking_id:

            message = (
                f"Booking found: {passenger['name']}, "
                f"{passenger['source']} to {passenger['destination']}. "
                f"Status: Waiting."
            )

            return redirect(url_for("home", message=message))

    return redirect(url_for(
        "home",
        message="Booking ID not found."
    ))


# Cancel ticket
@app.route("/cancel", methods=["POST"])
def cancel():

    booking_id = request.form.get("booking_id", type=int)

    # Cancel confirmed booking
    for passenger in bookings:

        if passenger["id"] == booking_id:

            bookings.remove(passenger)

            # FIFO: promote first waiting passenger
            if waiting_queue:

                promoted = waiting_queue.popleft()

                bookings.append(promoted)

                message = (
                    f"Booking {booking_id} cancelled. "
                    f"{promoted['name']} (ID {promoted['id']}) "
                    f"is now confirmed."
                )

            else:

                message = (
                    f"Booking {booking_id} cancelled successfully."
                )

            return redirect(url_for("home", message=message))

    # Cancel waiting-list booking
    for passenger in list(waiting_queue):

        if passenger["id"] == booking_id:

            waiting_queue.remove(passenger)

            return redirect(url_for(
                "home",
                message=f"Waiting-list booking {booking_id} cancelled."
            ))

    return redirect(url_for(
        "home",
        message="Booking ID not found."
    ))


# Run Flask application
if __name__ == "__main__":

    app.run(
        debug=False,
        use_reloader=False,
        port=5000
    )
