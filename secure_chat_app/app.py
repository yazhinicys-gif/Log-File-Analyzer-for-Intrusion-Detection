
from flask import Flask, render_template, request
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = "development-secret-change-me"

socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="threading",
    logger=True,
    engineio_logger=True
)

# Store connected users and public keys
connected_users = {}
room_public_keys = {}


@app.route("/")
def home():
    return render_template("index.html")


# JOIN CHAT
@socketio.on("join")
def handle_join(data):

    username = data.get("username", "").strip()
    room = data.get("room", "").strip()

    if not username or not room:
        return {"success": False, "message": "Invalid username or room"}

    sid = request.sid

    join_room(room)

    connected_users[sid] = {
        "username": username,
        "room": room
    }

    print(f"{username} joined room {room}")

    # Send existing public keys to the new user
    existing_keys = room_public_keys.get(room, {})

    for existing_sid, user_data in existing_keys.items():

        if existing_sid != sid:

            emit(
                "receive_public_key",
                {
                    "username": user_data["username"],
                    "public_key": user_data["public_key"]
                }
            )

    emit(
        "system_message",
        {"message": username + " joined the chat"},
        to=room
    )

    return {"success": True}


# RECEIVE AND SHARE PUBLIC KEY
@socketio.on("send_public_key")
def handle_public_key(data):

    sid = request.sid

    if sid not in connected_users:
        print("Unknown user tried to send a public key")
        return

    user = connected_users[sid]

    username = user["username"]
    room = user["room"]

    public_key = data.get("public_key", "")

    if not public_key:
        print("Empty public key received")
        return

    if room not in room_public_keys:
        room_public_keys[room] = {}

    # Store the user's public key
    room_public_keys[room][sid] = {
        "username": username,
        "public_key": public_key
    }

    print(f"Public key stored for {username} in room {room}")

    # Forward public key to other users
    emit(
        "receive_public_key",
        {
            "username": username,
            "public_key": public_key
        },
        to=room,
        include_self=False
    )

    print(f"Public key shared for {username}")


# RECEIVE AND FORWARD ENCRYPTED MESSAGE
@socketio.on("send_message")
def handle_message(data):

    sid = request.sid

    if sid not in connected_users:
        return

    user = connected_users[sid]

    username = user["username"]
    room = user["room"]

    encrypted_message = data.get("encrypted_message", "")

    if not encrypted_message:
        return

    emit(
        "receive_message",
        {
            "username": username,
            "encrypted_message": encrypted_message
        },
        to=room,
        include_self=False
    )

    print(f"Encrypted message forwarded from {username}")


# HANDLE USER DISCONNECTION
@socketio.on("disconnect")
def handle_disconnect(reason=None):

    sid = request.sid

    if sid in connected_users:

        user = connected_users.pop(sid)

        username = user["username"]
        room = user["room"]

        if room in room_public_keys:
            room_public_keys[room].pop(sid, None)

            if not room_public_keys[room]:
                del room_public_keys[room]

        emit(
            "system_message",
            {"message": username + " left the chat"},
            to=room
        )

        print(f"{username} disconnected")


# START APPLICATION
if __name__ == "__main__":

    print("Starting Secure Chat Application...")

    socketio.run(
        app,
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )


