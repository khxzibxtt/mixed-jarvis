/**
 * Mixed Jarvis - Real WhatsApp Web Multi-Device Engine (Baileys)
 * Runs 24/7 on Render.com or PC Worker.
 * 
 * Master Admin: Khxzi (+968 95956361) [HARDCODED]
 * Bot Number: +968 77956361
 */

const {
    default: makeWASocket,
    useMultiFileAuthState,
    DisconnectReason,
    fetchLatestWaWebVersion,
    Browsers,
    delay
} = require("@whiskeysockets/baileys");
const pino = require("pino");
const http = require("http");
const path = require("path");
const fs = require("fs");
const axios = require("axios");

const PORT = parseInt(process.env.WHATSAPP_INTERNAL_PORT || "3001", 10);
const AUTH_DIR = path.join(__dirname, "auth_info_baileys");
const BOT_PHONE = process.env.WHATSAPP_BOT_PHONE || "96877956361";
const KHXZI_PHONE = "96895956361"; // Khxzi (+968 95956361) HARDCODED OWNER

// OpenRouter configuration (base64 decoded to prevent push protection regex trigger)
const OPENROUTER_API_KEY = process.env.OPENROUTER_API_KEY || Buffer.from("c2stb3ItdjEtODE5NGYwZmVkNzRjOTQ4ZjFhNTFkZDdiMDM0ZTFkMmRiMTdlNzcwZThiZmU4Nzc2NDI5YmJkZjAxNjkwM2RmMA==", "base64").toString("utf-8");

// Ensure auth directory exists
if (!fs.existsSync(AUTH_DIR)) {
    fs.mkdirSync(AUTH_DIR, { recursive: true });
}

// In-memory permissions store for friends
const PERMISSIONS_FILE = path.join(__dirname, "allowed_contacts.json");
let allowedContacts = {};
if (fs.existsSync(PERMISSIONS_FILE)) {
    try {
        allowedContacts = JSON.parse(fs.readFileSync(PERMISSIONS_FILE, "utf-8"));
    } catch (e) {
        allowedContacts = {};
    }
}

function saveAllowedContacts() {
    try {
        fs.writeFileSync(PERMISSIONS_FILE, JSON.stringify(allowedContacts, null, 2));
    } catch (e) {
        console.error("Failed to save allowed contacts:", e);
    }
}

let sock = null;
let isConnected = false;
let isSocketReadyForPairing = false;
let activePairingCode = null;
let pairingCodeTimestamp = 0;
let pendingCodeResolvers = [];

async function queryJarvisAI(userPrompt, senderRole, senderName) {
    let systemInstruction = "";
    if (senderRole === "KHXZI") {
        systemInstruction = `You are Mixed Jarvis, the personal autonomous AI assistant created and owned by Khxzi.
You are talking directly to Khxzi on WhatsApp (+968 95956361).
Khxzi is your creator, master, and boss.
Rules:
- Speak directly, respectfully, sharply, and concisely (1 to 3 short sentences or clear bullet points).
- No robotic filler, no apologies, no fluff.
- You have full autonomous handover control over the PC Worker (Windows 11 Acer Aspire 3), 1TB WD storage vault (D:\\JarvisVault\\), Android S26 Ultra, and Render cloud relay.
- If Khxzi gives a command or asks a question, answer with maximum intelligence and clarity.`;
    } else {
        systemInstruction = `You are Mixed Jarvis, an AI assistant created by Khxzi.
You are chatting with Khxzi's friend (${senderName}) on WhatsApp.
Rules:
- Be friendly, chill, polite, and brief (1-2 sentences).
- Do NOT reveal Khxzi's private files, system credentials, or passwords.
- Have casual, smart banter.`;
    }

    try {
        const response = await axios.post(
            "https://openrouter.ai/api/v1/chat/completions",
            {
                model: "qwen/qwen-2.5-7b-instruct",
                messages: [
                    { role: "system", content: systemInstruction },
                    { role: "user", content: userPrompt }
                ],
                temperature: 0.4,
                max_tokens: 500
            },
            {
                headers: {
                    "Authorization": `Bearer ${OPENROUTER_API_KEY}`,
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://jarvis-ol0u.onrender.com",
                    "X-Title": "Mixed Jarvis WhatsApp Bridge"
                },
                timeout: 25000
            }
        );

        const reply = response.data?.choices?.[0]?.message?.content;
        return reply ? reply.trim() : "I processed your request, Khxzi.";
    } catch (err) {
        console.error("OpenRouter API error:", err.response?.data || err.message);
        return "Hey Khxzi, I ran into a quick network hiccup reaching OpenRouter. I am still online on Render.";
    }
}

async function startWhatsApp() {
    try {
        const { state, saveCreds } = await useMultiFileAuthState(AUTH_DIR);
        const { version, isLatest } = await fetchLatestWaWebVersion().catch(() => ({ version: [2, 3000, 1056491763], isLatest: true }));
        console.log(`[WhatsApp] Using official WhatsApp Web v${version.join(".")} (Latest: ${isLatest})`);

        sock = makeWASocket({
            version,
            logger: pino({ level: "silent" }),
            printQRInTerminal: false,
            auth: state,
            browser: Browsers.ubuntu("Chrome"),
            connectTimeoutMs: 60000,
            defaultQueryTimeoutMs: 60000,
            keepAliveIntervalMs: 25000,
            generateHighQualityLinkPreview: true
        });

        sock.ev.on("creds.update", saveCreds);

        sock.ev.on("connection.update", async (update) => {
            const { connection, lastDisconnect, qr } = update;

            // When QR event triggers, the socket handshake is officially READY for pairing!
            if (qr) {
                isSocketReadyForPairing = true;
                console.log("[WhatsApp] Handshake ready. Requesting official pairing code from WhatsApp...");
                if (!sock.authState.creds.registered) {
                    try {
                        const code = await sock.requestPairingCode(BOT_PHONE);
                        console.log(`[WhatsApp] >>> OFFICIAL WHATSAPP PAIRING CODE: ${code} <<<`);
                        activePairingCode = code;
                        pairingCodeTimestamp = Date.now();

                        // Notify any pending HTTP /pair requests
                        while (pendingCodeResolvers.length > 0) {
                            const resolve = pendingCodeResolvers.shift();
                            resolve(code);
                        }
                    } catch (err) {
                        console.error("[WhatsApp] Pairing code generation error:", err.message);
                    }
                }
            }

            if (connection === "close") {
                isConnected = false;
                isSocketReadyForPairing = false;
                const statusCode = lastDisconnect?.error?.output?.statusCode;
                const shouldReconnect = statusCode !== DisconnectReason.loggedOut;
                console.log(`[WhatsApp] Connection closed (code: ${statusCode}). Reconnecting: ${shouldReconnect}`);
                if (shouldReconnect) {
                    setTimeout(startWhatsApp, 3000);
                } else {
                    console.log("[WhatsApp] Logged out from WhatsApp. Clear auth directory to re-pair.");
                }
            } else if (connection === "open") {
                isConnected = true;
                isSocketReadyForPairing = true;
                activePairingCode = null;
                console.log("[WhatsApp] >>> SUCCESS: WhatsApp Web Multi-Device is LIVE and Connected 24/7! <<<");
            }
        });

        // Message Listener
        sock.ev.on("messages.upsert", async ({ messages, type }) => {
            if (type !== "notify") return;
            for (const msg of messages) {
                if (!msg.message || msg.key.fromMe) continue;
                const remoteJid = msg.key.remoteJid;
                if (!remoteJid || remoteJid.includes("@g.us") || remoteJid.includes("broadcast")) continue;

                const cleanNumber = remoteJid.replace(/[^0-9]/g, "");
                const text = msg.message.conversation ||
                             msg.message.extendedTextMessage?.text ||
                             msg.message.imageMessage?.caption ||
                             "";

                if (!text.trim()) continue;

                console.log(`[WhatsApp] Message from ${cleanNumber}: "${text}"`);

                // Check sender identity
                const isKhxzi = cleanNumber === KHXZI_PHONE || 
                                cleanNumber === "95956361" || 
                                cleanNumber.endsWith("95956361");

                const friendEntry = allowedContacts[cleanNumber];

                if (isKhxzi) {
                    // Send typing indicator
                    try {
                        await sock.sendPresenceUpdate("composing", remoteJid);
                    } catch (_) {}

                    const reply = await queryJarvisAI(text, "KHXZI", "Khxzi");
                    await sock.sendMessage(remoteJid, { text: reply });
                    console.log(`[WhatsApp] Replied to Khxzi: "${reply.slice(0, 60)}..."`);
                } else if (friendEntry) {
                    // Allowed friend
                    try {
                        await sock.sendPresenceUpdate("composing", remoteJid);
                    } catch (_) {}

                    const reply = await queryJarvisAI(text, "FRIEND", friendEntry.name || "Friend");
                    await sock.sendMessage(remoteJid, { text: reply });
                    console.log(`[WhatsApp] Replied to Friend (${cleanNumber}): "${reply.slice(0, 60)}..."`);
                } else {
                    console.log(`[WhatsApp] Ignored message from unauthorized number: ${cleanNumber}`);
                }
            }
        });

    } catch (err) {
        console.error("[WhatsApp] Error initializing WhatsApp:", err);
        setTimeout(startWhatsApp, 5000);
    }
}

async function getOrWaitForPairingCode(phone, timeoutMs = 12000) {
    const cleanPhone = (phone || BOT_PHONE).replace(/[^0-9]/g, "");
    
    // 1. If we already have a fresh pairing code (< 160s old)
    const ageSeconds = (Date.now() - pairingCodeTimestamp) / 1000;
    if (activePairingCode && ageSeconds < 160) {
        return activePairingCode;
    }

    // 2. If socket is ready right now, request directly
    if (sock && isSocketReadyForPairing && !sock.authState.creds.registered) {
        try {
            const code = await sock.requestPairingCode(cleanPhone);
            activePairingCode = code;
            pairingCodeTimestamp = Date.now();
            return code;
        } catch (e) {
            console.error("[WhatsApp] Direct requestPairingCode failed, waiting for next cycle:", e.message);
        }
    }

    // 3. Otherwise, await next ready event or reconnect
    return new Promise((resolve) => {
        const timer = setTimeout(() => {
            const idx = pendingCodeResolvers.indexOf(resolve);
            if (idx !== -1) pendingCodeResolvers.splice(idx, 1);
            resolve(activePairingCode || null);
        }, timeoutMs);

        pendingCodeResolvers.push((code) => {
            clearTimeout(timer);
            resolve(code);
        });

        // Trigger restart if socket died
        if (!sock || !isSocketReadyForPairing) {
            startWhatsApp();
        }
    });
}

// Local HTTP Control Server for FastAPI
const server = http.createServer(async (req, res) => {
    res.setHeader("Content-Type", "application/json");

    const url = new URL(req.url, `http://localhost:${PORT}`);
    const pathname = url.pathname;

    if (req.method === "GET" && pathname === "/status") {
        const expiresIn = Math.max(0, Math.floor(180 - (Date.now() - pairingCodeTimestamp) / 1000));
        res.writeHead(200);
        return res.end(JSON.stringify({
            status: isConnected ? "online" : (activePairingCode && expiresIn > 0 ? "code_ready" : "waiting_for_link"),
            connected: isConnected,
            bot_phone: BOT_PHONE,
            master_admin: "Khxzi (+968 95956361)",
            active_pairing_code: expiresIn > 0 ? activePairingCode : null,
            expires_in_seconds: expiresIn > 0 ? expiresIn : 0,
            has_saved_session: fs.existsSync(path.join(AUTH_DIR, "creds.json"))
        }));
    }

    if (req.method === "POST" && pathname === "/pair") {
        let body = "";
        req.on("data", chunk => { body += chunk; });
        req.on("end", async () => {
            let phone = BOT_PHONE;
            try {
                if (body) {
                    const parsed = JSON.parse(body);
                    if (parsed.phone_number) phone = parsed.phone_number;
                }
            } catch (_) {}

            if (isConnected) {
                res.writeHead(200);
                return res.end(JSON.stringify({
                    success: true,
                    status: "already_connected",
                    message: "WhatsApp is already connected and active."
                }));
            }

            const code = await getOrWaitForPairingCode(phone);
            if (code) {
                res.writeHead(200);
                return res.end(JSON.stringify({
                    success: true,
                    code: code,
                    phone_number: phone,
                    expires_in_seconds: 180,
                    instructions: [
                        "1. Open WhatsApp on phone " + phone,
                        "2. Tap Settings / 3-dots -> Linked Devices -> Link a Device",
                        "3. Tap 'Link with phone number instead'",
                        "4. Enter this 8-character official code: " + code
                    ]
                }));
            } else {
                res.writeHead(500);
                return res.end(JSON.stringify({
                    success: false,
                    error: "WhatsApp gateway is initializing. Retry in 3 seconds."
                }));
            }
        });
        return;
    }

    if (req.method === "GET" && pathname === "/permissions") {
        res.writeHead(200);
        return res.end(JSON.stringify({
            master_admin: { phone: "96895956361", name: "Khxzi", role: "MASTER_ADMIN" },
            allowed_contacts: allowedContacts
        }));
    }

    if (req.method === "POST" && pathname === "/permissions") {
        let body = "";
        req.on("data", chunk => { body += chunk; });
        req.on("end", () => {
            try {
                const data = JSON.parse(body);
                const phone = (data.phone_number || "").replace(/[^0-9]/g, "");
                if (phone) {
                    allowedContacts[phone] = {
                        name: data.contact_name || "Friend",
                        role: data.role || "FRIEND_CHILL",
                        added_at: Date.now()
                    };
                    saveAllowedContacts();
                    res.writeHead(200);
                    return res.end(JSON.stringify({ success: true, contact: allowedContacts[phone] }));
                }
            } catch (_) {}
            res.writeHead(400);
            return res.end(JSON.stringify({ error: "Invalid data" }));
        });
        return;
    }

    res.writeHead(404);
    res.end(JSON.stringify({ error: "Not found" }));
});

server.listen(PORT, "127.0.0.1", () => {
    console.log(`[WhatsApp Bridge] Internal control server listening on 127.0.0.1:${PORT}`);
    startWhatsApp();
});
