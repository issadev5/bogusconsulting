// Vercel-Funktion für das Formular „Erstgespräch anfragen“.
// Prüft die Anfrage und schickt sie als E-Mail an das eigene Postfach.
//
// Umgebungsvariablen (Vercel → Project → Settings → Environment Variables):
//   SMTP_USER  Postfach, über das gesendet wird (z. B. die Gmail-Adresse)
//   SMTP_PASS  App-Passwort dieses Postfachs (nicht das normale Passwort)
// Optional:
//   MAIL_TO    Empfänger, Standard: SMTP_USER
//   SMTP_HOST  Standard: smtp.gmail.com
//   SMTP_PORT  Standard: 465 (SSL)

const nodemailer = require('nodemailer');

const ANLIEGEN = ['Stellen besetzen', 'Neue Kunden gewinnen', 'Website & Digitalisierung', 'Noch unklar'];
const EMAIL = /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[a-z]{2,}$/i;

// Steuerzeichen (auch Zeilenumbrüche) entfernen und Länge begrenzen
const clean = (value, max) => String(value ?? '').replace(/[\u0000-\u001f\u007f]+/g, ' ').trim().slice(0, max);
const isEmail = (value) => EMAIL.test(value);
const isPhone = (value) => /^[+0-9 ()/.-]+$/.test(value) && value.replace(/\D/g, '').length >= 6;

// Anfragen von fremden Websites ablehnen (Browser schicken immer einen Origin mit)
function sameOrigin(req) {
  const origin = req.headers.origin;
  if (!origin) return true;
  const host = String(req.headers['x-forwarded-host'] || req.headers.host || '').split(',')[0].trim();
  try {
    return new URL(origin).host === host;
  } catch {
    return false;
  }
}

function readBody(req) {
  try {
    const body = req.body;
    if (body && typeof body === 'object' && !Buffer.isBuffer(body)) return body;
    if (typeof body === 'string' || Buffer.isBuffer(body)) return JSON.parse(body.toString());
  } catch {
    // ungültiges JSON
  }
  return null;
}

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ ok: false, error: 'method' });
  }
  if (!sameOrigin(req)) return res.status(403).json({ ok: false, error: 'origin' });

  const body = readBody(req);
  if (!body) return res.status(400).json({ ok: false, error: 'invalid' });

  // Unsichtbares Feld: Menschen lassen es leer, Spam-Bots füllen es aus.
  if (clean(body.website, 200)) return res.status(200).json({ ok: true });

  const data = {
    anliegen: clean(body.anliegen, 40),
    details: clean(body.details, 500),
    ort: clean(body.ort, 120),
    name: clean(body.name, 120),
    kontakt: clean(body.kontakt, 160),
  };
  const valid = ANLIEGEN.includes(data.anliegen)
    && data.name
    && (isEmail(data.kontakt) || isPhone(data.kontakt))
    && body.datenschutz === true;
  if (!valid) return res.status(400).json({ ok: false, error: 'invalid' });

  const { SMTP_USER, SMTP_PASS } = process.env;
  if (!SMTP_USER || !SMTP_PASS) {
    console.error('Anfrageformular: SMTP_USER oder SMTP_PASS ist nicht gesetzt.');
    return res.status(500).json({ ok: false, error: 'config' });
  }

  const port = Number(process.env.SMTP_PORT) || 465;
  const transporter = nodemailer.createTransport({
    host: process.env.SMTP_HOST || 'smtp.gmail.com',
    port,
    secure: port === 465,
    auth: { user: SMTP_USER, pass: SMTP_PASS },
  });

  const replyByMail = isEmail(data.kontakt);
  const received = new Intl.DateTimeFormat('de-DE', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Europe/Berlin' }).format(new Date());
  const text = [
    'Neue Anfrage über das Formular „Erstgespräch anfragen“:',
    '',
    `Anliegen: ${data.anliegen}`,
    `Details: ${data.details || '–'}`,
    `Ort des Betriebs: ${data.ort || '–'}`,
    `Name: ${data.name}`,
    `Kontakt: ${data.kontakt}`,
    '',
    `Eingegangen am ${received} Uhr.`,
    replyByMail ? `Mit „Antworten“ geht die E-Mail direkt an ${data.name}.` : 'Rückmeldung bitte telefonisch.',
  ].join('\n');

  try {
    await transporter.sendMail({
      from: { name: 'BogusConsulting Website', address: SMTP_USER },
      to: process.env.MAIL_TO || SMTP_USER,
      replyTo: replyByMail ? { name: data.name, address: data.kontakt } : undefined,
      subject: `Neue Anfrage: ${data.anliegen} – ${data.name}`,
      text,
    });
  } catch (error) {
    // Keine Formularinhalte ins Log schreiben, nur die Fehlerart
    console.error('Anfrageformular: Versand fehlgeschlagen –', error.code || error.message);
    return res.status(502).json({ ok: false, error: 'send' });
  }

  return res.status(200).json({ ok: true });
};
