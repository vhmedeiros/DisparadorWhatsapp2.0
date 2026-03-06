import makeWASocket, {
    useMultiFileAuthState,
    DisconnectReason
} from '@whiskeysockets/baileys';

import express from 'express';
import bodyParser from 'body-parser';
import async from 'async';
import path from 'path';
import fs from 'fs';
import pino from 'pino';
import crypto from 'crypto';

// --- INJEÇÃO MATEMÁTICA PARA DOCKER ALPINE ---
if (!globalThis.crypto) {
    globalThis.crypto = crypto.webcrypto;
}
// ---------------------------------------------

import { fileURLToPath } from 'url';
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const logger = pino({ level: 'silent' });
const app = express();
const port = 3000;

app.use(bodyParser.json());

const sessions = {};
const groupJidsCache = {};

const sendQueue = async.queue(async (task) => {
    const { sessionId, jid, message } = task;
    const session = sessions[sessionId];

    if (!session || session.state !== 'open') throw new Error(`Sessão não aberta.`);

    try {
        console.log(`[${sessionId}] Preparando envio para ${jid}...`);

        // --- PREPARAÇÃO DO GRUPO (Obrigatório para sessões novas) ---
        // Força a biblioteca a descobrir quem está no grupo para gerar as chaves
        if (jid.endsWith('@g.us')) {
            console.log(`[${sessionId}] Baixando metadados dos participantes...`);
            await session.conn.groupMetadata(jid);
        }

        const sendResult = await session.conn.sendMessage(jid, { text: message });
        console.log(`[${sessionId}] ✅ Sucesso absoluto no envio!`);
        return sendResult;
    } catch (e) {
        console.error(`[${sessionId}] ❌ Erro Fatal no envio:`, e.message || e);
        throw e;
    }
}, 1);

async function syncGroups(sessionId, conn) {
    console.log(`[${sessionId}] Iniciando sincronização de grupos...`);
    try {
        const groups = await conn.groupFetchAllParticipating();
        let count = 0;
        for (const [jid, metadata] of Object.entries(groups)) {
            const groupName = metadata.subject;
            if (groupName) {
                groupJidsCache[groupName.toLowerCase()] = jid;
                count++;
            }
        }
        console.log(`[${sessionId}] Sincronização concluída: ${count} grupos.`);
    } catch (e) {
        setTimeout(() => syncGroups(sessionId, conn), 5000);
    }
}

async function startSession(sessionId) {
    // =======================================================================
    // O BYPASS DO WINDOWS (Solução do gargalo de I/O)
    // Direcionamos a pasta para a raiz nativa do Linux no Docker (/tmp).
    // O WSL não espelha isso, permitindo gravações em nanossegundos.
    // =======================================================================
    const authDir = `/app/sessoes/auth_info_${sessionId}`;

    const { state, saveCreds } = await useMultiFileAuthState(authDir);

    const version = [6, 7, 1];
    console.log(`[${sessionId}] Iniciando sessão v${version.join('.')} (FS: Native Linux)`);

    const conn = makeWASocket({
        version,
        auth: state,
        printQRInTerminal: false,
        logger: logger,
        getMessage: async () => ({}),
        shouldIgnoreJid: (jid) => false,
    });

    sessions[sessionId] = { conn, state: 'connecting', qrCode: null };

    conn.ev.on('connection.update', (update) => {
        const { connection, lastDisconnect, qr } = update;

        if (qr) {
            sessions[sessionId].qrCode = qr;
            sessions[sessionId].state = 'qr_required';
        }

        if (connection === 'close') {
            const shouldReconnect = lastDisconnect.error?.output?.statusCode !== DisconnectReason.loggedOut;
            sessions[sessionId].state = shouldReconnect ? 'closed' : 'loggedOut';
            if (shouldReconnect) setTimeout(() => startSession(sessionId), 5000);
        } else if (connection === 'open') {
            sessions[sessionId].state = 'open';
            sessions[sessionId].qrCode = null;
            console.log(`[${sessionId}] ✅ Conectado com sucesso!`);
            syncGroups(sessionId, conn);
        }
    });

    conn.ev.on('messages.upsert', async ({ messages }) => {
        if (!messages.length) return;
        const message = messages[0];
        const jid = message.key.remoteJid;
        if (message.key.fromMe || !jid.endsWith('@g.us')) return;

        try {
            const metadata = await conn.groupMetadata(jid);
            if (metadata.subject && !groupJidsCache[metadata.subject.toLowerCase()]) {
                groupJidsCache[metadata.subject.toLowerCase()] = jid;
            }
        } catch (e) { }
    });

    conn.ev.on('creds.update', saveCreds);

    sessions[sessionId].conn = conn;
    return sessions[sessionId];
}

// ENDPOINTS DA API REST
app.post('/session/start', async (req, res) => {
    const { sessionId } = req.body;
    let session = sessions[sessionId];
    if (!session || session.state === 'loggedOut' || session.state === 'failed_auth') {
        session = await startSession(sessionId);
    }
    res.json({ sessionId, state: session.state, qrCode: session.qrCode });
});

app.post('/send_message', async (req, res) => {
    const { sessionId, jid: rawJid, message } = req.body;
    const session = sessions[sessionId];
    if (!session || session.state !== 'open') return res.status(503).json({ status: 'error' });

    let jidToSend = rawJid;
    if (!rawJid.includes('@')) {
        jidToSend = groupJidsCache[rawJid.toLowerCase()] || `${rawJid.toLowerCase().replace(/ /g, '_')}@g.us`;
    }

    sendQueue.push({ sessionId, jid: jidToSend, message });
    res.json({ status: 'queued', message: 'Mensagem na fila.' });
});

// app.get('/group_jids', (req, res) => res.json(groupJidsCache));

// --- ROTA CORRIGIDA: BUSCA GRUPOS ISOLADOS POR SESSÃO ---
app.get('/group_jids', async (req, res) => {
    const sessionId = req.query.sessionId;

    // 1. Validação: A sessão existe e está conectada?
    if (!sessionId || !sessions[sessionId] || sessions[sessionId].state !== 'open') {
        return res.json({});
    }

    try {
        const conn = sessions[sessionId].conn;
        
        // 2. Pergunta diretamente ao Baileys os grupos DAQUELA conexão específica
        const groups = await conn.groupFetchAllParticipating();
        const sessionGroups = {};

        // 3. Monta o dicionário limpo apenas para esta conta
        for (const [jid, metadata] of Object.entries(groups)) {
            if (metadata.subject) {
                // Mantém o nome original com maiúsculas/minúsculas para ficar bonito no Django
                sessionGroups[metadata.subject] = jid; 
            }
        }
        
        res.json(sessionGroups);
    } catch (error) {
        console.error(`[${sessionId}] Erro ao buscar grupos específicos:`, error);
        res.json({});
    }
});

app.get('/session/state', (req, res) => {
    const sessionId = req.query.sessionId;
    if (!sessionId) return res.status(400).json({ status: 'error' });
    const session = sessions[sessionId];
    res.json(session ? { sessionId, state: session.state, qrCode: session.qrCode } : { sessionId, state: 'NOT_INIT' });
});

app.post('/session/state', (req, res) => {
    const sessionId = req.body.sessionId;
    if (!sessionId) return res.status(400).json({ status: 'error' });
    const session = sessions[sessionId];
    res.json(session ? { sessionId, state: session.state, qrCode: session.qrCode } : { sessionId, state: 'NOT_INIT' });
});

app.listen(port, () => console.log(`🚀 Node.js PRO rodando na porta ${port}`));