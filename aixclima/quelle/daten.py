# Inhalte der Website. Fakten stammen von www.aixclima.de (Stand 30.12.2026).
BASIS = "https://www.aixclima.de"
TEL, TEL_L = "02406 9762144", "+4924069762144"
MOB, MOB_L = "0173 9225342", "+491739225342"
MAIL = "info@aixclima.de"
STR, PLZ, ORT = "Humboldtstraße 28", "52134", "Herzogenrath"

LEISTUNGEN = [
  dict(slug="klimaanlagen", name="Klimaanlagen", kurz="Für Wohnung, Haus, Büro und EDV-Raum. Im Sommer kühl, auf Wunsch im Winter auch warm.",
    titel="Klimaanlage einbauen lassen in der Region Aachen | Aix Clima", desc="Split-Klimaanlage für Wohnung, Haus oder Büro: Beratung vor Ort, Montage in 1 bis 2 Tagen, 2.500 bis 4.000 € inkl. Einbau. Aix Clima aus Herzogenrath.",
    h1="Klimaanlagen für Zuhause und Betrieb", lead="Damit Sie im Sommer gut schlafen und in Ruhe arbeiten. Wir planen die Anlage passend zum Raum, bauen sie ein und sind auch danach für Sie da.",
    abs=[("Welche Anlage passt zu Ihnen?", "<p>Für einen Raum reichen meist ein Gerät innen und eines außen. Das nennt sich Mono-Split. Sollen mehrere Räume kühl werden, hängen mehrere Innengeräte an einem Außengerät, das ist Multi-Split. In großen Gebäuden versorgt ein VRV-System jeden Raum einzeln.</p><p>Alle drei können auch heizen. Die Anlage arbeitet dann als Luft-Luft-Wärmepumpe und entlastet im Frühjahr und Herbst Ihre Heizung.</p>"),
         ("Was wir klimatisieren", "<p>Wohnungen, Häuser und Dachgeschosse, Büros und Praxen, Läden und Gastronomie, EDV-Räume und Industriehallen. Auf Wunsch wird die Luft auch entfeuchtet, befeuchtet oder gefiltert.</p>"),
         ("Was der Einbau kostet", "<p>Eine Split-Anlage für einen Raum liegt inklusive Montage bei 2.500 bis 4.000 €. Für mehrere Räume sind es 4.000 bis 8.000 €, je nach Leitungsweg und Effizienz. Das sind Erfahrungswerte. Den genauen Preis nennen wir Ihnen nach dem Termin vor Ort, der kostenlos und unverbindlich ist.</p>"),
         ("Wie lange es dauert", "<p>Eine einfache Split-Anlage ist nach ein bis zwei Tagen fertig, Multi-Split oder ein Umbau nach drei bis fünf Tagen. Kernbohrung und Kältemittelleitung sind dabei.</p>")]),
  dict(slug="kaeltetechnik", name="Kältetechnik", kurz="Kühlräume, Tiefkühlanlagen und Kühlung für Maschinen in Produktion, Lager und Handel.",
    titel="Kältetechnik in Aachen: Kühl- und Tiefkühlanlagen | Aix Clima", desc="Kälteanlagen für Produktion, Lager und Handel in der Region Aachen. Beratung, Planung, Einbau und Wartung aus einer Hand. Mit Notfallnummer.",
    h1="Kältetechnik für Produktion, Lager und Handel", lead="Fällt die Kühlung aus, steht oft der ganze Betrieb. Wir bauen Anlagen, die sparsam laufen, und kommen, wenn doch einmal etwas ist.",
    abs=[("Von Prozesskühlung bis Tiefkühllager", "<p>Wir halten Räume auf Temperatur, kühlen Maschinen und Abläufe in der Produktion und bauen Kühl- und Tiefkühlräume für Herstellung und Lager.</p>"),
         ("Beratung, Planung, Einbau", "<p>Sie haben von Anfang bis Ende denselben Ansprechpartner. Wir rechnen aus, wie viel Kälte Sie brauchen, planen die Anlage, bauen sie ein und nehmen sie in Betrieb.</p>"),
         ("Wenn es eilt", f"<p>Bei einem Ausfall erreichen Sie uns unter <a href='tel:{MOB_L}'>{MOB}</a>, auch über WhatsApp. Ein Foto vom Typenschild und von der Fehlermeldung hilft uns, gleich das richtige Material mitzubringen.</p>")]),
  dict(slug="lueftungstechnik", name="Lüftungstechnik", kurz="Frische Luft in der Wohnung, saubere Luft in der Halle. Die Wärme bleibt dabei im Haus.",
    titel="Lüftungsanlagen in Aachen: Wohnung und Industrie | Aix Clima", desc="Kontrollierte Wohnraumlüftung mit Wärmerückgewinnung und Industrielüftung mit Spezialfiltern. Planung und Einbau in der Region Aachen.",
    h1="Lüftungstechnik für Wohnung und Industrie", lead="Frische Luft, ohne dass die Wärme durchs Fenster verschwindet. Und saubere Luft dort, wo gearbeitet wird.",
    abs=[("Wohnungslüftung mit Wärmerückgewinnung", "<p>Verbrauchte Luft geht hinaus, frische kommt herein, und die Wärme bleibt im Haus. Das hilft auch gegen Feuchtigkeit in gut gedämmten Gebäuden.</p>"),
         ("Industrielüftung", "<p>In Werkstatt und Produktion filtern wir belastete Luft heraus. Welche Anlage nötig ist, hängt davon ab, was in der Luft ist.</p>"),
         ("Schadstoffe messen und filtern", "<p>Wir untersuchen die Schadstoffbelastung und wählen danach chemische oder physikalische Spezialfilter aus.</p>")]),
  dict(slug="wartung", name="Wartung und Service", kurz="Wir reinigen, desinfizieren und prüfen Ihre Anlage. Die kleine Wartung gibt es ab 120 €.",
    titel="Klimaanlage warten lassen in Aachen ab 120 € | Aix Clima", desc="Wartung für Ihre Klimaanlage: Filterreinigung, Desinfektion, Kältemittel und Dichtheit. Kleine Wartung 120 bis 180 €, große 200 bis 300 €.",
    h1="Wartung und Service für Klimaanlagen", lead="Eine gepflegte Anlage kühlt besser und riecht nicht. Ohne Wartung braucht sie 10 bis 20 Prozent mehr Strom.",
    abs=[("Was bei der Wartung passiert", "<ul><li>Kältemittel prüfen und bei Bedarf nachfüllen</li><li>Filter reinigen, Gerät desinfizieren, Funktionen testen</li><li>Dichtheit prüfen und Lecks suchen</li><li>Verschleißteile austauschen</li></ul>"),
         ("Was es kostet", "<table><caption>Schätzpreise aus unserer Erfahrung</caption><tr><th scope='row'>Kleine Wartung</th><td>120 bis 180 €</td></tr><tr><th scope='row'>Große Wartung mit Prüfung</th><td>200 bis 300 €</td></tr><tr><th scope='row'>Filterwechsel zusätzlich</th><td>20 bis 50 €</td></tr></table>"),
         ("Wie oft", "<p>Einmal im Jahr, für die Hygiene und für die Garantie. Die Dichtheit prüfen wir alle zwei bis drei Jahre. Die Filter können Sie zwischendurch selbst reinigen, am besten alle drei bis sechs Monate.</p>"),
         ("Es riecht oder kühlt nicht mehr richtig?", "<p>Meist hilft es, den Filter zu reinigen. Bleibt der Geruch, braucht das Gerät eine Desinfektion. Lässt die Kühlung nach, kann Kältemittel fehlen. Dann suchen wir das Leck.</p>")]),
]

FAQ = [
  ("Was kostet die Installation einer Klimaanlage?", "Eine Split-Anlage für einen Raum kostet inklusive Montage 2.500 bis 4.000 €. Für mehrere Räume mit Multi-Split sind es 4.000 bis 8.000 €, je nach Rohrführung und Effizienz. Mobile Geräte ohne Einbau gibt es für 300 bis 1.000 €. Alle Preise sind Schätzpreise aus unserer Erfahrung."),
  ("Wie lange dauert der Einbau?", "Eine einfache Split-Anlage ist nach ein bis zwei Tagen fertig. Multi-Split oder ein Umbau dauert drei bis fünf Tage. Kernbohrung und Kältemittelleitung sind inklusive."),
  ("Wie oft muss eine Klimaanlage gewartet werden?", "Wir empfehlen eine Wartung im Jahr, für Hygiene und Garantie. Alle zwei bis drei Jahre kommt eine Dichtheitsprüfung dazu. Die Filter sollten alle drei bis sechs Monate gereinigt oder gewechselt werden."),
  ("Was kostet die Wartung?", "Die kleine Wartung kostet 120 bis 180 €, die große mit Prüfung 200 bis 300 €. Ein Filterwechsel kommt mit 20 bis 50 € dazu."),
  ("Was gehört zu einer professionellen Wartung?", "Wir kontrollieren das Kältemittel und füllen es bei Bedarf nach, reinigen die Filter, desinfizieren das Gerät, prüfen alle Funktionen, suchen nach Lecks und tauschen Verschleißteile aus."),
  ("Brauche ich eine Genehmigung?", "Ein kleiner Einbau ist baurechtlich oft unproblematisch. Bei größeren Systemen sollte die Genehmigung geprüft werden, auch mit Blick auf die Nachbarn. Wichtig sind Lärmschutz und der Ablauf des Kondenswassers. Wer zur Miete wohnt, fragt vorher den Vermieter."),
  ("Wie halte ich die Stromkosten niedrig?", "Geräte mit A+++ senken den Verbrauch um 30 bis 50 Prozent. Dazu helfen Timer und Nachtmodus. Eine regelmäßige Wartung vermeidet 10 bis 20 Prozent Mehrverbrauch."),
  ("Was tun bei Geruch oder schwacher Kühlung?", "Reinigen Sie zuerst den Filter oder tauschen Sie ihn aus. Bleibt der Geruch, hilft eine professionelle Desinfektion. Kühlt die Anlage schwach, lassen Sie prüfen, ob Kältemittel austritt."),
  ("Kommen Sie zur Beratung vorbei?", "Ja, unverbindlich und kostenlos in unserer Region. Wir sehen uns die Räume an und planen danach die passende Anlage. Rufen Sie an oder schreiben Sie uns."),
  ("Kühlt eine Klimaanlage wirklich oder ist das nur Luftzug?", "Sie kühlt wirklich. Das Gerät innen nimmt die Wärme aus der Raumluft auf, das Kältemittel trägt sie nach draußen, und das Außengerät gibt sie dort ab. Die Temperatur im Raum sinkt messbar. Ein Ventilator kann das nicht, er bewegt die warme Luft nur."),
  ("Wie groß muss die Klimaanlage sein?", "Als grobe Faustregel rechnet man mit 60 bis 100 Watt Kühlleistung pro Quadratmeter. Unterm Dach, bei großen Fenstern oder vielen Menschen im Raum braucht es mehr. Beim Termin sehen wir uns den Raum an und rechnen es genau aus."),
  ("Gibt es Vorgaben für die Temperatur am Arbeitsplatz?", "Ja, die Technische Regel für Arbeitsstätten ASR A3.5. Über 26 Grad soll der Arbeitgeber etwas gegen die Hitze tun, über 30 Grad muss er. Über 35 Grad ist ein Raum ohne besondere Schutzmaßnahmen nicht als Arbeitsraum geeignet."),
  ("Was kostet eine Klimaanlage für einen Betrieb?", "Ein einzelner Büroraum liegt mit Einbau bei 2.500 bis 4.000 €, mehrere Räume bei 4.000 bis 8.000 €. Das sind Schätzpreise aus unserer Erfahrung. Hallen, Kühlräume und ganze Gebäude planen wir einzeln, den Preis bekommen Sie nach dem Termin bei Ihnen."),
]

# Startseite: was eine Klimaanlage im Alltag ändert. (Zeichen, Überschrift, Text)
NUTZEN = [
  ("mond", "Nachts durchschlafen", "Sie stellen die Temperatur ein, und die Anlage hält sie bis zum Morgen. Im Leisebetrieb hören Sie davon kaum etwas."),
  ("schlauch", "Kein Ventilator, kein Schlauch", "Das Gerät hängt oben an der Wand. Nichts steht im Weg, kein Fenster muss offen bleiben und kein Wassertank läuft voll."),
  ("dach", "Auch unterm Dach auszuhalten", "Schlafzimmer, Kinderzimmer, Homeoffice: Räume, die Sie im Juli sonst meiden, können Sie wieder ganz normal benutzen."),
  ("tropfen", "Weniger schwül", "Beim Kühlen zieht die Anlage Feuchtigkeit aus der Luft. Das merken Sie besonders an den drückenden Tagen vor einem Gewitter."),
]
# Vergleich: (Bild, Breite, Höhe, Name, Ergebnis, Text, Stufe)
VERGLEICH = [
  ("ventilator", "Ventilator", "Der Raum bleibt warm", "Er bewegt die warme Luft nur. Das tut auf der Haut kurz gut, im Zimmer wird es aber kein Grad kühler.", "heiss"),
  ("mobil", "Mobiles Gerät", "Hilft ein bisschen", "Es bläst die Abluft durch den Schlauch nach draußen. Durch das offene Fenster strömt warme Luft nach. Und der Kompressor brummt im Zimmer.", "lau"),
  ("klima", "Fest eingebaute Klimaanlage", "Der ganze Raum wird kühl", "Sie holt die Wärme aus dem Zimmer und gibt sie draußen ab. Das Fenster bleibt zu, und die Temperatur, die Sie einstellen, wird gehalten.", "kuehl"),
]
# Erfahrung und Arbeitsweise, nach den Aussagen auf www.aixclima.de
VERTRAUEN = [
  ("Beratung vor Ort", "Wir sehen uns Ihre Räume an, rechnen die Leistung aus und empfehlen, was Sie wirklich brauchen."),
  ("Kosten im Blick", "Sie wissen vor dem Einbau, was die Anlage kostet. Kurze Wege im Betrieb halten den Preis vernünftig."),
  ("Alles aus einer Hand", "Gerät, Leitungen, Einbau und Wartung kommen von uns. Sie haben immer denselben Ansprechpartner."),
  ("Geräte mit Gewährleistung", "Wir bauen nur Geräte bekannter Hersteller ein, zum Beispiel von Toshiba und Samsung."),
]
ABLAUF = [("Termin bei Ihnen", "Wir schauen uns alles vor Ort an. In unserer Region ist das kostenlos und unverbindlich."), ("Planung", "Wie groß ist der Raum, wo steht die Sonne, wo passt das Außengerät hin? Danach wissen Sie, welche Anlage Sie brauchen."), ("Einbau", "Eine Anlage für einen Raum ist nach ein bis zwei Tagen fertig. Danach können Sie einschalten."), ("Wartung", "Einmal im Jahr reinigen und prüfen wir das Gerät. So kühlt es gut und riecht nicht.")]
ABLAUF_G = [("Termin im Betrieb", "Wir sehen uns Räume, Maschinen und Leitungswege an. In unserer Region ist das kostenlos und unverbindlich."), ("Planung", "Wir rechnen aus, wie viel Kälte Sie brauchen, und klären, wo die Außengeräte stehen können."), ("Einbau", "Wann wir bei Ihnen arbeiten, sprechen wir vorher mit Ihnen ab. Kernbohrungen und Leitungen gehören dazu."), ("Wartung", "Einmal im Jahr reinigen und prüfen wir die Anlage, alle zwei bis drei Jahre auch die Dichtheit.")]
# Gewerbeseite
STUFEN = [("26", "Über 26 °C", "soll der Arbeitgeber etwas gegen die Hitze tun."), ("30", "Über 30 °C", "muss er wirksame Maßnahmen ergreifen."), ("35", "Über 35 °C", "ist der Raum ohne besondere Schutzmaßnahmen nicht mehr als Arbeitsraum geeignet.")]
BEREICHE = [
  ("fassade", "Büro und Praxis", "Ihr Team kann auch an heißen Tagen konzentriert arbeiten, und im Wartezimmer schwitzt niemand. Jeder Raum lässt sich einzeln einstellen."),
  ("lokal", "Laden und Gastronomie", "Deckenkassetten verteilen die kühle Luft gleichmäßig und brauchen keinen Platz an der Wand. Ihre Gäste bleiben auch im August gern sitzen."),
  ("saal", "Saal und Seminarraum", "Viele Menschen bringen viel Wärme mit. Runde Kassetten an der Decke blasen in alle Richtungen, so sitzt niemand direkt im Luftstrom."),
  ("flachdach", "EDV-Raum, Lager und Produktion", "Server, Maschinen und Ware brauchen das ganze Jahr Kühlung. Dafür bauen wir Klimaanlagen, Kühlräume und Prozesskühlung."),
]
SYSTEME = [("Split", "Ein Raum", "Ein Gerät innen, eines außen. Für das einzelne Büro, den Laden oder den EDV-Raum."), ("Multi-Split", "Mehrere Räume", "Mehrere Innengeräte hängen an einem Außengerät. Für Praxis, Kanzlei oder Etage."), ("VRV-System", "Ganzes Gebäude", "Viele Innengeräte an einem gemeinsamen Netz, jeder Raum wird einzeln geregelt. Kühlt und heizt."), ("Kälteanlage", "Ware und Maschinen", "Kühlraum, Tiefkühllager oder Prozesskühlung, ausgelegt auf das, was Sie kühlen müssen.")]

_ar = ["ECO Digital Inverter, selbstreinigend und sehr leise", "Kühlen, heizen, entfeuchten und ventilieren", "Kühlbetrieb bis -15 °C Außentemperatur mit Winterbetriebseinrichtung", "Vier Ventilatorstufen, automatischer Betriebsartenwechsel", "Good Sleep Mode und Silent Mode", "Full-HD-Filter 60, korrosionsgeschützte Wärmetauscher", "Infrarotfernbedienung mit 24-Stunden-Timer inklusive"]
_ce = ["ECO Digital Inverter, selbstreinigend und sehr leise", "SmartThings-WLAN, Sprachsteuerung und GPS-Geofencing", "Kühlen, heizen, entfeuchten und ventilieren", "Vier Ventilatorstufen, automatischer Betriebsartenwechsel", "Good Sleep Mode und Silent Mode", "Full-HD-Filter 60, korrosionsgeschützte Wärmetauscher", "Infrarotfernbedienung mit 24-Stunden-Timer inklusive"]
def _s(slug, name, n, art):
    if art == "ar": return dict(slug=slug, name=f"Samsung Airise AR {n}", kurz="Wandgerät mit Digital Inverter, selbstreinigend.", typ="Wandgerät", innen=f"AR {n} TXHZAWKN/EU", aussen=f"AR {n} TXHZAWKX-T/EU", punkte=_ar, lief="Lieferzeit etwa zwei Wochen.", bilder=["airise-set", "airise-aussen", "airise-fernbedienung"], marke="Samsung")
    return dict(slug=slug, name=f"Samsung CEBU Living {n}", kurz="Wandgerät für Wohnräume mit WLAN und Sprachsteuerung.", typ="Wandgerät für Wohnräume", innen=f"{n} TXFYAWKN/EU", aussen=f"{n} TXFYAWKX/EU", punkte=_ce, lief="Lieferzeit etwa zwei Wochen. Inklusive je 5 m Leitung, Schlauch und Kabel sowie Montagekonsole. Preis ohne Montage.", bilder=["airise-set", "airise-aussen", "airise-fernbedienung"], marke="Samsung")
PRODUKTE = [
  dict(slug="toshiba-klimaanlagen-set-ras-b07g3kvsgb-e-ras-07j2avsg-e-wandgeraet-shorai-edge-black", name="Toshiba Shorai Edge Black", kurz="Mattschwarz, 2,0 kW, A+++, ab 19 dB(A). Preis inklusive Montage.", typ="Wandgerät, 2,0 kW", innen="RAS-B07G3KVSGB-E", aussen="RAS-07J2AVSG-E", marke="Toshiba",
    punkte=["2,0 kW Kühlen, 2,7 kW Heizen, Effizienzklasse A+++", "Innengerät ab 19 dB(A)", "Kühlt bei -15 bis 46 °C und heizt bei -15 bis 24 °C Außentemperatur", "HADA Care Flow: kühlt ohne direkten Luftzug", "Ultra-Pure-Filter gegen Feinstaub", "WLAN und Steuerung per App, Wochentimer", "Frostschutz: hält 8 °C, wenn Sie länger weg sind"], lief="Lieferzeit etwa zwei Wochen. Inklusive Montage, je 5 m Leitung, Schlauch und Kabel sowie Konsole.", bilder=["shorai-innen", "shorai-aussen", "shorai-fernbedienung"]),
  _s("typ-airise-technik-ar-09-r32-nasa", "", "09", "ar"), _s("typ-airise-technik-ar-12-r32-nasa", "", "12", "ar"), _s("typ-airise-technik-ar-18-r32-nasa", "", "18", "ar"),
  _s("cebu-living-09-wandgeraete-fuer-wohnraeume", "", "09", "ce"), _s("cebu-living-12-wandgeraet-fuer-wohnraeume", "", "12", "ce"),
]

GALERIE = [
  ("dach", "Wandgerät in einem ausgebauten Dachgeschoss", 1600, 1200), ("flachdach", "Mehrere Außengeräte auf einem Flachdach", 900, 1600),
  ("lokal", "Deckenkassette zwischen Holzbalken", 1200, 1600), ("tuerkis", "Wandgerät vor türkisfarbener Wand", 1200, 1600),
  ("saal", "Runde 360-Grad-Kassette unter einer Saaldecke", 1800, 875), ("bus", "Unser Bus vor einem Einfamilienhaus", 1600, 1100),
  ("ziegel", "Außengerät auf einem Ziegeldach, auf Schienen montiert", 1800, 811), ("klinker", "Außengerät an einer Klinkerwand", 923, 1400),
  ("backstein", "Zwei Samsung-Außengeräte neben einer Solaranlage", 1600, 1200), ("fassade", "Klimatisierung eines Backsteingebäudes, Leitungen in weißem Kanal", 1600, 1200),
  ("rot", "Wandgerät neben einer Tür, Leitungen im Kanal nach oben geführt", 1600, 1200), ("zweige", "Wandgerät vor gemusterter Tapete", 1600, 1200),
  ("waermepumpe", "Außengerät, mit Hebebühne an der Hauswand montiert", 1200, 1600), ("wand", "Wandgerät an einer Klinkerwand", 1600, 1200), ("messe", "Unser Stand auf einer Messe", 1600, 1200),
]
STIMMEN = [
  ("Sehr selten findet man Handwerker, die schnell und gleichzeitig zuverlässig arbeiten. Herr Ghattas und sein Team sind gründlich, von der Auftragsvergabe bis hin zum Aufbau der Klimaanlagen.", "Phani", "Klimaanlage installieren"),
  ("Er beantwortete jede noch so „dumme“ Frage ausführlich und für Laien verständlich. Ein Fachmann, wie er im Buche steht.", "Roland", "Wartung Klimaanlagen"),
  ("Der Techniker war pünktlich und hat seine Arbeit sehr gewissenhaft ausgeführt. Ich war insgesamt sehr zufrieden!", "Burkhard", "Klimaanlage installieren"),
]
ORTE = [("Herzogenrath", 50.868, 6.094), ("Aachen", 50.776, 6.084), ("Würselen", 50.819, 6.130), ("Alsdorf", 50.877, 6.163), ("Baesweiler", 50.910, 6.186), ("Eschweiler", 50.818, 6.263), ("Stolberg", 50.770, 6.226), ("Übach-Palenberg", 50.921, 6.119), ("Geilenkirchen", 50.966, 6.119), ("Jülich", 50.922, 6.358)]

NUTZEN_G = [
  ("Klarer Kopf bei der Arbeit", "Wer nicht schwitzt, arbeitet ruhiger und macht weniger Fehler."),
  ("Gäste und Kunden bleiben", "In einem kühlen Laden sieht man sich in Ruhe um, im Lokal bestellt man noch etwas."),
  ("Vorgaben im Griff", "Über 30 Grad muss der Arbeitgeber handeln. Mit einer Anlage halten Sie die Temperatur."),
  ("Technik läuft weiter", "Server, Maschinen und Ware bleiben auf der Temperatur, die sie brauchen."),
]
# Fragen auf der Beratungsseite: (Name, Frage, Hinweis, Antworten, Bedingung). Bedingung: nur zeigen, wenn die genannte Antwort passt
WO = [("Wohnung", "privat", "quiz-wohnung"), ("Haus", "privat", "quiz-haus"), ("Büro oder Praxis", "gewerbe", "quiz-buero"), ("Laden oder Lokal", "gewerbe", "quiz-lokal"), ("Halle oder Saal", "gewerbe", "quiz-saal"), ("EDV-Raum oder Lager", "gewerbe", "quiz-dach")]
QUIZ = [
  ("anliegen", "Was brauchen Sie?", "", ["Eine neue Klimaanlage", "Wartung", "Reparatur", "Kältetechnik oder Lüftung"], ""),
  ("raeume", "Wie viele Räume sollen kühl werden?", "", ["Ein Raum", "Zwei Räume", "Drei oder mehr", "Weiß ich noch nicht"], "neu privat"),
  ("flaeche", "Wie groß ist die Fläche ungefähr?", "", ["Bis 50 m²", "50 bis 150 m²", "Über 150 m²", "Weiß ich noch nicht"], "neu gewerbe"),
  ("miete", "Wohnen Sie zur Miete?", "Zur Miete brauchen Sie für den Einbau das Okay vom Vermieter. Beraten lassen können Sie sich auch vorher.", ["Nein, es gehört uns", "Ja, Vermieter ist einverstanden", "Ja, noch nicht gefragt"], "neu privat"),
  ("wann", "Wann soll es losgehen?", "", ["So bald wie möglich", "In den nächsten drei Monaten", "Bis zum nächsten Sommer", "Ich informiere mich erst"], ""),
]
