
const socket = io();

let username = "";
let room = "";

let keyPair = null;
let publicKeys = {};

const login = document.getElementById("login");
const chat = document.getElementById("chat");
const messages = document.getElementById("messages");

const encoder = new TextEncoder();
const decoder = new TextDecoder();

document.getElementById("joinButton").onclick = joinChat;
document.getElementById("sendButton").onclick = sendMessage;

document.getElementById("messageInput").addEventListener(
    "keydown",
    event => {
        if (event.key === "Enter") sendMessage();
    }
);


// SOCKET CONNECTION
socket.on("connect", () => {
    console.log("Socket connected:", socket.id);
});

socket.on("connect_error", error => {
    console.error("Socket connection error:", error);
});


// JOIN CHAT AND GENERATE KEYS
async function joinChat() {

    if (!socket.connected) {
        alert("Please wait for the server connection.");
        return;
    }

    username = document.getElementById("username").value.trim();
    room = document.getElementById("room").value.trim();

    if (!username || !room) {
        alert("Enter your name and room!");
        return;
    }

    try {

        console.log("Generating RSA keys...");

        keyPair = await crypto.subtle.generateKey(
            {
                name: "RSA-OAEP",
                modulusLength: 2048,
                publicExponent: new Uint8Array([1, 0, 1]),
                hash: "SHA-256"
            },
            true,
            ["encrypt", "decrypt"]
        );

        const exportedPublicKey =
            await crypto.subtle.exportKey(
                "spki",
                keyPair.publicKey
            );

        const publicKeyBase64 =
            arrayBufferToBase64(exportedPublicKey);

        console.log("RSA keys generated.");

        // Join room and wait for server acknowledgement
        socket.emit("join", { username, room }, response => {

            if (!response || !response.success) {
                console.error("Room joining failed:", response);
                alert("Could not join the chat room.");
                return;
            }

            console.log("Successfully joined:", room);

            login.hidden = true;
            chat.hidden = false;

            document.getElementById("roomTitle").textContent =
                "Room: " + room;

            // Send public key after joining
            socket.emit("send_public_key", {
                username,
                room,
                public_key: publicKeyBase64
            });

            console.log("Public key sent:", username);

            addMessage("System", "Encryption keys generated!");
        });

    } catch (error) {
        console.error("Join error:", error);
        alert("Could not generate encryption keys.");
    }
}


// RECEIVE PUBLIC KEY
socket.on("receive_public_key", async data => {

    console.log("PUBLIC KEY EVENT RECEIVED!");
    console.log("Sender:", data.username);

    try {

        if (!data.username || !data.public_key) {
            throw new Error("Invalid public key data");
        }

        // Ignore our own key
        if (data.username === username) return;

        // Verify that the received key can be imported
        await crypto.subtle.importKey(
            "spki",
            base64ToArrayBuffer(data.public_key),
            {
                name: "RSA-OAEP",
                hash: "SHA-256"
            },
            false,
            ["encrypt"]
        );

        publicKeys[data.username] = data.public_key;

        console.log("Public key stored:", data.username);
        console.log("Available recipients:", Object.keys(publicKeys));

        addMessage(
            "System",
            data.username + "'s public key received!"
        );

    } catch (error) {
        console.error("Public key import failed:", error);
    }
});


// ENCRYPT MESSAGE
async function encryptMessage(message, publicKeyBase64) {

    const publicKeyBytes =
        base64ToArrayBuffer(publicKeyBase64);

    const publicKey = await crypto.subtle.importKey(
        "spki",
        publicKeyBytes,
        {
            name: "RSA-OAEP",
            hash: "SHA-256"
        },
        false,
        ["encrypt"]
    );

    const aesKey = await crypto.subtle.generateKey(
        {
            name: "AES-GCM",
            length: 256
        },
        true,
        ["encrypt", "decrypt"]
    );

    const rawAESKey =
        await crypto.subtle.exportKey("raw", aesKey);

    const nonce = crypto.getRandomValues(
        new Uint8Array(12)
    );

    const ciphertext = await crypto.subtle.encrypt(
        {
            name: "AES-GCM",
            iv: nonce
        },
        aesKey,
        encoder.encode(message)
    );

    const encryptedAESKey = await crypto.subtle.encrypt(
        {
            name: "RSA-OAEP"
        },
        publicKey,
        rawAESKey
    );

    return JSON.stringify({
        encrypted_key: arrayBufferToBase64(encryptedAESKey),
        nonce: arrayBufferToBase64(nonce),
        ciphertext: arrayBufferToBase64(ciphertext)
    });
}


// DECRYPT MESSAGE
async function decryptMessage(packageText) {

    const data = JSON.parse(packageText);

    const encryptedAESKey =
        base64ToArrayBuffer(data.encrypted_key);

    const aesKeyBytes = await crypto.subtle.decrypt(
        {
            name: "RSA-OAEP"
        },
        keyPair.privateKey,
        encryptedAESKey
    );

    const aesKey = await crypto.subtle.importKey(
        "raw",
        aesKeyBytes,
        {
            name: "AES-GCM"
        },
        false,
        ["decrypt"]
    );

    const decrypted = await crypto.subtle.decrypt(
        {
            name: "AES-GCM",
            iv: new Uint8Array(
                base64ToArrayBuffer(data.nonce)
            )
        },
        aesKey,
        base64ToArrayBuffer(data.ciphertext)
    );

    return decoder.decode(decrypted);
}


// SEND ENCRYPTED MESSAGE
async function sendMessage() {

    const input = document.getElementById("messageInput");
    const message = input.value.trim();

    if (!message) return;

    const recipients = Object.keys(publicKeys);

    if (recipients.length === 0) {
        alert("No recipient public key received yet!");
        return;
    }

    try {

        for (const recipient of recipients) {

            const encrypted = await encryptMessage(
                message,
                publicKeys[recipient]
            );

            socket.emit("send_message", {
                username,
                room,
                encrypted_message: encrypted
            });
        }

        addMessage("You", message);
        input.value = "";

    } catch (error) {
        console.error("Encryption error:", error);
        alert("Message encryption failed.");
    }
}


// RECEIVE AND DECRYPT MESSAGE
socket.on("receive_message", async data => {

    try {

        const decrypted = await decryptMessage(
            data.encrypted_message
        );

        addMessage(data.username, decrypted);

    } catch (error) {

        console.error("Decryption error:", error);

        addMessage(
            "System",
            "Could not decrypt message from " + data.username
        );
    }
});


// SYSTEM MESSAGES
socket.on("system_message", data => {
    addMessage("System", data.message);
});


// BASE64 HELPERS
function arrayBufferToBase64(buffer) {

    const bytes = new Uint8Array(buffer);
    let binary = "";

    bytes.forEach(byte => {
        binary += String.fromCharCode(byte);
    });

    return btoa(binary);
}


function base64ToArrayBuffer(base64) {

    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);

    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }

    return bytes.buffer;
}


// DISPLAY MESSAGES
function addMessage(sender, text) {

    const item = document.createElement("div");
    item.className = "message";

    const name = document.createElement("strong");
    name.textContent = sender + ": ";

    const content = document.createElement("span");
    content.textContent = text;

    item.append(name, content);

    messages.appendChild(item);
    messages.scrollTop = messages.scrollHeight;
}


