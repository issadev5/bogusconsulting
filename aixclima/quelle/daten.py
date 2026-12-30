# Inhalte der Website. Fakten stammen von www.aixclima.de (Stand 30.12.2026).
BASIS = "https://www.aixclima.de"
TEL, TEL_L = "02406 9762144", "+4924069762144"
MOB, MOB_L = "0173 9225342", "+491739225342"
MAIL = "info@aixclima.de"
STR, PLZ, ORT = "Humboldtstraße 28", "52134", "Herzogenrath"

LEISTUNGEN = [
  dict(slug="klimaanlagen", name="Klimaanlagen", kurz="Für Wohnung, Haus, Büro und EDV-Raum. Mono-Split, Multi-Split und VRV, auf Wunsch auch zum Heizen.",
    titel="Klimaanlage einbauen lassen in Aachen & Herzogenrath | Aix Clima", desc="Split-Klimaanlage für Wohnung, Haus oder Büro: Beratung vor Ort, Montage in 1 bis 2 Tagen, 2.500 bis 4.000 € inkl. Einbau. Aix Clima aus Herzogenrath.",
    h1="Klimaanlagen für Zuhause und Betrieb", lead="Ein gutes Raumklima merkt man daran, dass man es nicht merkt. Wir planen die Anlage passend zum Raum, bauen sie ein und bleiben danach ansprechbar.",
    abs=[("Welche Anlage passt zu Ihnen?", "<p>Für einen einzelnen Raum reicht meist eine Mono-Split-Anlage: ein Gerät innen, eines außen, dazwischen eine Kältemittelleitung. Sollen mehrere Räume kühl werden, hängen bei einer Multi-Split-Anlage mehrere Innengeräte an einem Außengerät. In größeren Gebäuden arbeiten VRV-Systeme, die jeden Raum einzeln versorgen.</p><p>Alle drei können auch heizen. Dann läuft die Anlage als Luft-Luft-Wärmepumpe und übernimmt in der Übergangszeit einen Teil der Heizung.</p>"),
         ("Was wir klimatisieren", "<p>Wohnungen, Häuser und Dachgeschosse, Büros und Praxen, Läden und Gastronomie, EDV-Räume und Industriehallen. Neben Kühlen und Heizen gehören Entfeuchten, Befeuchten und Filtern der Luft dazu.</p>"),
         ("Was der Einbau kostet", "<p>Eine Split-Anlage für einen Raum liegt inklusive Montage bei 2.500 bis 4.000 €. Für mehrere Räume sind es 4.000 bis 8.000 €, je nach Leitungsweg und Effizienz. Das sind Erfahrungswerte. Den genauen Preis nennen wir Ihnen nach dem Termin vor Ort, der kostenlos und unverbindlich ist.</p>"),
         ("Wie lange es dauert", "<p>Eine einfache Split-Anlage ist nach ein bis zwei Tagen fertig, Multi-Split oder ein Umbau nach drei bis fünf Tagen. Kernbohrung und Kältemittelleitung sind dabei.</p>")]),
  dict(slug="kaeltetechnik", name="Kältetechnik", kurz="Prozesskühlung, Kühlräume und Tiefkühlanlagen für Produktion, Lager und Handel.",
    titel="Kältetechnik in Aachen: Kühl- und Tiefkühlanlagen | Aix Clima", desc="Kälteanlagen für Produktion, Lager und Handel in der Region Aachen. Beratung, Planung, Einbau und Wartung aus einer Hand. Mit Notfallnummer.",
    h1="Kältetechnik für Produktion, Lager und Handel", lead="Wenn die Kühlung ausfällt, steht der Betrieb. Wir planen Kälteanlagen, die sparsam laufen, und kümmern uns, wenn doch einmal etwas ist.",
    abs=[("Von Prozesskühlung bis Tiefkühllager", "<p>Wir bauen Anlagen für die Temperierung von Räumen, für die Kühlung von Maschinen und Prozessen sowie für Kühl- und Tiefkühlräume in Fabrikation und Lagerung.</p>"),
         ("Beratung, Planung, Einbau", "<p>Sie haben von Anfang bis Ende denselben Ansprechpartner. Wir nehmen die Last auf, legen die Anlage aus, bauen sie ein und nehmen sie in Betrieb.</p>"),
         ("Wenn es eilt", f"<p>Bei einem Ausfall erreichen Sie uns unter <a href='tel:{MOB_L}'>{MOB}</a>, auch über WhatsApp. Ein Foto vom Typenschild und von der Fehlermeldung hilft uns, gleich das richtige Material mitzubringen.</p>")]),
  dict(slug="lueftungstechnik", name="Lüftungstechnik", kurz="Kontrollierte Wohnungslüftung mit Wärmerückgewinnung, Industrielüftung und Filterung.",
    titel="Lüftungsanlagen in Aachen: Wohnung und Industrie | Aix Clima", desc="Kontrollierte Wohnraumlüftung mit Wärmerückgewinnung und Industrielüftung mit Spezialfiltern. Planung und Einbau in der Region Aachen.",
    h1="Lüftungstechnik für Wohnung und Industrie", lead="Frische Luft, ohne dass die Wärme durchs Fenster verschwindet. Und saubere Luft dort, wo gearbeitet wird.",
    abs=[("Wohnungslüftung mit Wärmerückgewinnung", "<p>Verbrauchte Luft geht hinaus, frische kommt herein, und die Wärme bleibt im Haus. Das hilft auch gegen Feuchtigkeit in gut gedämmten Gebäuden.</p>"),
         ("Industrielüftung", "<p>In Werkstatt und Produktion filtern wir belastete Luft heraus. Welche Anlage nötig ist, hängt davon ab, was in der Luft ist.</p>"),
         ("Schadstoffe messen und filtern", "<p>Wir untersuchen die Schadstoffbelastung und wählen danach chemische oder physikalische Spezialfilter aus.</p>")]),
  dict(slug="wartung", name="Wartung und Service", kurz="Filter, Kältemittel, Dichtheit, Desinfektion. Kleine Wartung ab 120 €.",
    titel="Klimaanlage warten lassen in Aachen ab 120 € | Aix Clima", desc="Wartung für Ihre Klimaanlage: Filterreinigung, Desinfektion, Kältemittel und Dichtheit. Kleine Wartung 120 bis 180 €, große 200 bis 300 €.",
    h1="Wartung und Service für Klimaanlagen", lead="Eine gewartete Anlage kühlt besser, riecht nicht und braucht 10 bis 20 Prozent weniger Strom als eine vernachlässigte.",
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
]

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
  ("dach", "Wandgerät in einem ausgebauten Dachgeschoss", 1600, 1200), ("flachdach", "Mehrere Außengeräte auf einem Flachdach in der Innenstadt", 900, 1600),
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
