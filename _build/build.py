#!/usr/bin/env python3
"""Builds sameoldsamsara.xyz, the almanac (v3, Oct 28 2026).

Run from anywhere: python3 _build/build.py   (Jekyll skips folders starting with _, so this never goes live)
Writes: index.html, land/, films/, wear/, say-hi/, patterns/ (+ one page per pattern), bead-lab/, about/, road/ (pneuma nomads, PN look), ig/ yt/ pin/
(link-in-bio versions, noindex), jewelry/ shop/ and contact/ (addresses people guess, they point at wear/ and say-hi/), 404.html,
beadingpatterns.html (old url, points to patterns/), llms.txt, robots.txt, sitemap.xml.
Copies pattern images from Same Old Samsara/Patterns/<design>/UPLOAD TO ETSY/ when they exist.
Makes the phone sized copies of every picture in images/r/ (see pic() below). Commit that folder with the rest.

To update: change EPISODES / JEWELRY / PATTERNS / SPOTS below and rerun.
  - a new episode → one dict at the top of EPISODES. While you're there, check the APPAREL + JEWELRY pieces are still for sale (and the apparel prices) and bump WEAR_CHECKED
  - Kit account made → paste the form id into KIT_FORM (signups move from the Google Form to Kit)
  - rotate the free pattern → move "featured": True to another free pattern (every free one has its own page, pdf at assets/<file>.pdf)
"""
import datetime, html, json, pathlib, shutil, struct, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
COWORK = ROOT.parent.parent                       # Claude CoWork/
PATTERN_SRC = COWORK / "Same Old Samsara/Patterns"
SITE = "https://sameoldsamsara.xyz"
GOOGLE_VERIFY = "y7ndACI0Ppc_jZEAmxNFMrK5n-c8N7hskw8efVKoxJQ"  # Search Console token: paste only the content="..." value from the HTML tag, then rebuild + push

YT = "https://www.youtube.com/@sameoldsamsara"
SHOP = "https://sameoldsamsara.etsy.com"
DIGITALS = "https://samsaradigitals.etsy.com"
DEPOP = "https://depop.com/sameoldsamsara"
IG = "https://instagram.com/sameoldsamsara"
TT = "https://tiktok.com/@sameoldsamsara"
PIN = "https://pinterest.com/sameoldsamsara"
PN = SITE + "/road/"
NEWSLETTER = "https://docs.google.com/forms/d/e/1FAIpQLScRgNsfZYcnLNtfIYfRxKKghsxMu-UJ_4P8csSh8ErWM_AfNA/viewform?usp=header"
COFFEE = "https://buymeacoffee.com/sameoldsamsara"
# the free pattern signup (js/patterns.js). KIT_FORM = the number in the Kit form's embed code (app.kit.com/forms/<id>/subscriptions).
# empty = signups go to the old newsletter Google Form instead (same list Chad already has), so nothing waits on the Kit account.
KIT_FORM = "10244514"
GFORM_POST = "https://docs.google.com/forms/d/e/1FAIpQLScRgNsfZYcnLNtfIYfRxKKghsxMu-UJ_4P8csSh8ErWM_AfNA/formResponse"
GFORM_FIELDS = {"email": "entry.1728941795", "name": "entry.2006408268", "ok": "entry.1744470812", "about": "entry.2070174567"}
# the bird on the site: "crow" (since Nov 18) or "raven" (how it was). THIS ONE WORD SWITCHES IT: the 3D bird in the walk,
# its call, every place the copy names it, and the still prints (images/birds/<bird>/ is copied over images/walk/ on build).
# the emblem and the logo are the same drawing either way. to switch back: set "raven", run this file, commit, push.
BIRD = "crow"

# /go = the address inside the QR code at the end of the YouTube episodes (the QR tree end card). THE CODE NEVER CHANGES,
# only this line does. to send people somewhere else: put the new address here (a full https:// link, or SITE + "/films/"),
# run this file, commit, push. a minute or two later every QR code ever shown points at the new place.
GO_TO = SITE + "/yt/"
LAND_DAY_ONE = "2026-09"  # month only in public, never the exact day

# /road = pneuma nomads (winter travel), in the PN look, not the almanac. pneumanomads.xyz points here.
PN_YT = "https://youtube.com/@pneumanomads"
PN_IG = "https://instagram.com/pneumanomads"
PN_TT = "https://tiktok.com/@pneumanomads"
# this is the profile, not one playlist. it has six public playlists and none is named for the road, so Chad has to say which
# one is "what we play in the truck" (asked Nov 12). then this becomes https://open.spotify.com/playlist/<id>
PN_SPOTIFY = "https://open.spotify.com/user/chadriley722"
PN_SPOTIFY_TEXT = "spotify"
PN_COFFEE = "https://buymeacoffee.com/sameoldsamsara"
ROAD_LATEST = {"id": "NMxLh7pHhDY", "title": "salem in october.", "place": "Salem, Massachusetts", "label": "vlog 18", "len": "8:20",
               "img": "images/road/latest-vlog.jpg"}

# newest first. a new episode = one dict here + its thumbnail at images/epN-name.jpg (1280x720). date = the day it went live.
EPISODES = [
    {"id": "1bBJ6ABeYgc", "title": "we bought raw land to build a homestead. our first season living off grid.", "label": "season 1 · episode 11", "len": "34:33", "date": "2026-12-20",
     "img": "images/ep11-first-season.jpg", "blurb": "The season 1 finale. Our whole first season out here, from the spring that was gone three days after we found it to the mud that kept the RV for the winter. Then Chad hikes down to the river for the trail cam cards, goes through the 2027 list and walks through an idea for turning the old shed into a little camp. The very next day it snows."},
    {"id": "kcGF1LhPFZ8", "title": "our rv is stuck, so i built a garden bed from the mess.", "label": "season 1 · episode 10", "len": "10:18", "date": "2026-12-13",
     "img": "images/ep10-might-work.jpg", "blurb": "One more day of rain and the meadow is a swamp again, so Chad stops waiting for it to dry and builds a garden bed out of the mess. The ruined cardboard goes down on the grass, the muddy boards go on top, and it might work. Then he tries to fill in the ruts. The shovel loses to the mud, so he uses his hands, and he thinks it looks worse."},
    {"id": "zwJU-zepRKA", "title": "how to winterize an rv stuck on an off grid homestead.", "label": "season 1 · episode 9", "len": "23:56", "date": "2026-12-06",
     "img": "images/ep9-winterization.jpg", "blurb": "Winter is coming and the RV isn't going anywhere, so Chad winterizes it right where it sits. It's his first time and he films every step, including the ones he gets wrong. Nothing comes out of the lines until every faucet is open, the slides get remembered after the batteries are already out, and a mouse trap goes off on him."},
    {"id": "krrkdihS7dE", "title": "what not to do when your rv is stuck.", "label": "season 1 · episode 8", "len": "17:57", "date": "2026-11-29",
     "img": "images/ep8-made-it-worse.jpg", "blurb": "We go back up with plywood, 2x12s and a stack of cardboard that was supposed to become garden beds. The truck goes down under the weight of the RV again. We try going slow, we try a jack, we try digging, and at some point the camera just stops. The next day a wrecker pulls the truck out, and the RV stays for the winter."},
    {"id": "9aohs9HeK98", "title": "our first snow off grid. the rv is still stuck.", "label": "season 1 · episode 7", "len": "25:24", "date": "2026-11-25",
     "img": "images/ep7-still-stuck.jpg", "blurb": "The RV is still stuck in the mud, and overnight the rain turns to snow. We stay at Chad's mom's and drive back to check on it, try a leaf blower on the ruts and throw out a tray of acorns that waited too long. Then we pull the cards from the trail cams and watch them on the couch. Deer, a coyote and one big cat."},
    {"id": "JIMyqwNDwpg", "title": "we tried to leave. our truck sank in the mud.", "label": "season 1 · episode 6", "len": "23:41", "date": "2026-11-21",
     "img": "images/ep6-truck-sank.jpg", "blurb": "One dry day to get the fifth wheel off the land before the snow. About a second after we start rolling, the weight of the RV pushes the back of the truck down into the mud. Boards, branches, gravel dug out of our own driveway and one argument later, the truck is free by sunset. Our home is not."},
    {"id": "ieGJnPSMPlM", "title": "we put 5 trail cams on our 34 acres.", "label": "season 1 · episode 5", "len": "23:42", "date": "2026-11-14",
     "img": "images/ep5-trail-cams.jpg", "blurb": "The trail cams finally go up, one that sends photos to a phone and four that save to SD cards. The first check catches exactly two animals, us. Before that the RV scrapes on our own driveway, and after it come an air pruning bed, bear scratches in the woods and a mushroom hunt that finds almost nothing."},
    {"id": "UhMJZrZttDI", "title": "hunting for a lost well.", "label": "season 1 · episode 4", "len": "26:41", "date": "2026-11-07",
     "img": "images/ep4-lost-well.jpg", "blurb": "A neighbor says there's an old well somewhere on the land, so Chad builds a contraption out of a pipe and some wire and goes looking. We move the house site, find a giant sycamore leaf on an island in the river, and the trail cam catches its first raccoon."},
    {"id": "SDIN5Jiadio", "title": "peak fall. then the cold came.", "label": "season 1 · episode 3", "len": "25:51", "date": "2026-10-31",
     "img": "images/ep3-peak-fall.jpg", "blurb": "Red maples, gold goldenrod, then frost and the first snow. Four RV tires changed on soft ground, two bear stories, one tree that had to come down, and a few 28 degree nights that made the call for us."},
    {"id": "YDUcJU_dp78", "title": "our first month on 34 acres.", "label": "season 1 · episode 2", "len": "23:33", "date": "2026-10-26",
     "img": "images/ep2-month-one.jpg", "blurb": "No tractor and no brush hog, just a scythe, a push mower and a lot of goldenrod. We cut a path to the old shed, move the RV onto the land and ride out the first thunderstorm."},
    {"id": "xSpspkCw9og", "title": "we bought land.", "label": "season 1 · episode 1", "len": "41:24", "date": "2026-10-17",
     "img": "images/ep1-we-bought-land.jpg", "blurb": "34 acres of goldenrod and woods in Central New York. How we found it, the rough perc test, and the first walk as owners."},
]

# the wear page: the apparel first, then the jewelry. all of it is also on the stand at the wear stop on the home page, and in our tent on /road (see "the stand" below).
# id = the Etsy listing number. img = a square photo in images/shop/. alt = what's in the photo.
# When a piece is gone for good, take its line out. WEAR_CHECKED = the last day someone opened every listing: the build nags when it's old.
# Dec 21, 2026: all sixteen opened on Etsy. The four apparel pieces and six of the twelve jewelry pieces had an "add to cart" button.
# Taken off that day, Etsy said "Sorry, this item is unavailable": opossum earrings (4448169054), jellyfish earrings (4448186827),
# green stone + hex nut bracelet (4448132656), squid earrings (4446242488), rainbow fringe earrings (4441796123),
# wavy rainbow loom bracelet (1698489768). Their photos are still in images/shop/ if one comes back.
WEAR_CHECKED = "2026-12-21"

# APPAREL: what we designed, in page order (Chad, Dec 21: the crewneck goes first). Printed or stitched to order by our print partners.
# stand = its spot on the stand in the walk and in the market tent on /road (walk/mesh.js STAND, road/shapes.js MARKET). keep the four words as they are.
# more = the other photos you flip through on its card there, after img: the print close up, then the whole fit or the back. real photos only, square, in images/shop/.
# short = the word under its little picture on the home page, row = a shorter price for that little picture. price IS shown, so look at it on Etsy whenever you bump WEAR_CHECKED.
# blurb + fit come from the listing copy in Same Old Samsara/Etsy Overhaul 2026-12/READY TO UPLOAD/<piece>/UPLOAD.md.
# The mushrooms really are all from the land: the list of every clip and photo is in Merch/land shirts 2026-11/README.md ("Sources").
APPAREL = [
    {"name": "mushroom crewneck", "stand": "crew", "short": "crewneck", "kind": "crewneck", "id": "4621361001", "price": "$49.99", "img": "images/shop/crewneck.jpg",
     "alt": "Chad standing in a meadow in a washed black crewneck with a big collage of mushrooms printed on the front",
     "more": [("images/shop/crewneck-print.jpg", "close up of the mushroom collage on the washed black crewneck, dozens of mushrooms packed together"),
              ("images/shop/crewneck-fit.jpg", "Chad standing in a meadow in the crewneck, jeans and boots, hands in his pockets")],
     "blurb": "Nearly every mushroom we found in our woods in 2026, cut out of our own photos and video and packed into one collage. It's printed big on the front of a heavy, washed black cotton crewneck.",
     "fit": "Sizes S to 2XL. Chad is 6 ft tall and wears a medium."},
    {"name": "eternal return hoodie", "stand": "hoodie", "short": "hoodie", "kind": "hoodie", "id": "4621366726", "price": "$59.99", "img": "images/shop/hoodie.jpg",
     "alt": "Chad standing in a meadow in an off white hoodie with eternal return in small rust letters on the chest and a small crow on the last letter",
     "more": [("images/shop/hoodie-print.jpg", "close up of eternal return in small rust typewriter letters on the off white hoodie, with a black crow on the last letter"),
              ("images/shop/hoodie-back.jpg", "Chad from behind in the off white hoodie, showing the plain back and the hood")],
     "blurb": "\"eternal return.\" in small rust typewriter letters, with our crow sitting on the last letter. It's the old idea that everything comes back around. A thick, roomy hoodie in a warm off white.",
     "fit": "Sizes S to 2XL. Chad is 6 ft tall and wears a medium."},
    {"name": "crow tee", "stand": "tee", "short": "crow tee", "kind": "t-shirt", "id": "4641276082", "price": "$40 to $44", "row": "from $40", "img": "images/shop/crow-tee.jpg",
     "alt": "Chad standing in a meadow in a bone colored t-shirt with same old samsara in small rust letters and a small crow on the chest",
     "more": [("images/shop/crow-tee-print.jpg", "close up of same old samsara in small rust letters on the bone tee, with a black crow on the last letter"),
              ("images/shop/crow-tee-fit.jpg", "Chad standing in snowy woods in the crow tee, jeans and boots, looking off to the side")],
     "blurb": "A small \"same old samsara.\" and our crow on the chest of a heavy cotton tee, dyed so it looks faded and broken in from day one.",
     "fit": "Sizes S to 3XL. It's a boxy, oversized cut. Chad is 6 ft tall and wears a small, which sits like a regular fit on him."},
    {"name": "bronze beanie", "stand": "beanie", "short": "beanie", "kind": "beanie", "id": "4620285309", "price": "$40", "img": "images/shop/beanie.jpg",
     "alt": "Chad looking down so the cuff of a bronze rib knit beanie faces the camera, with same old samsara stitched on it in cream thread",
     "more": [("images/shop/beanie-print.jpg", "close up of same old samsara stitched in cream thread on the cuff of the bronze beanie"),
              ("images/shop/beanie-side.jpg", "Chad from the side in the bronze beanie, showing the folded cuff and the soft top")],
     "blurb": "Our name, stitched in cream on the cuff of a soft rib knit beanie. Warm without being bulky.",
     "fit": "One size."},
]

# JEWELRY: no prices here on purpose, they change on Etsy and nobody remembers to change them here. Each piece links to its own listing.
# The first one is the jewelry's little picture on the stand. Its card there flips through all of these. STAND_JEWELRY below says "most of them one seed bead at a time", so look at that line when this list changes.
JEWELRY = [
    {"name": "cream + olive fringe", "kind": "earrings", "id": "4426089724", "img": "images/shop/cream-olive.jpg",
     "alt": "long cream and olive beaded fringe earrings"},
    {"name": "alien head earrings", "kind": "earrings", "id": "4446213329", "img": "images/shop/alien-head.jpg",
     "alt": "green beaded alien head earrings on a kraft card"},
    {"name": "monstera leaf huggies", "kind": "earrings", "id": "4438493438", "img": "images/shop/monstera.jpg",
     "alt": "three monstera leaf charm huggie earrings in an open hand"},
    {"name": "key huggie", "kind": "earrings", "id": "4440654558", "img": "images/shop/key-huggie.jpg",
     "alt": "a small antique bronze key charm on a huggie hoop, in an open hand"},
    {"name": "cream spiral rope bracelet", "kind": "bracelet", "id": "4445038667", "img": "images/shop/cream-spiral.jpg",
     "alt": "a cream spiral rope beaded bracelet in an open hand"},
    {"name": "matte black bracelet", "kind": "bracelet", "id": "4444516925", "img": "images/shop/matte-black.jpg",
     "alt": "a matte black seed bead bracelet with a few strands, in an open hand"},
]

# file = old card image assets/<file>.jpg (and assets/<file>.pdf when free). design = folder in Patterns/ with the v2 chart.
# one entry per pattern. everything is free since Nov 22, 2026 (moved off Etsy). etsy = the old listing number, kept for redirects + pins.
# pdfs = [(label, file)] when there's more than one pdf. old_pdf = the pdf is the old style (not the v2 builder), so the "inside" list stays short.
PATTERNS = [
    {"file": "christmastree", "design": "christmastree", "slug": "christmas-tree", "name": "christmas tree", "type": "brick stitch", "cats": ["christmas"],
     "free": True, "hold": True,       # v1 hasn't been test stitched and the ornaments need a redo (Chad, Nov 12). don't feature it till then
     "blurb": "A three tier pine with a gold star and a few lights. One piece worked up from the widest row, so it's a good first pattern. Free for the holidays."},
    {"file": "pumpkin", "slug": "pumpkin", "name": "pumpkin", "type": "brick stitch", "cats": ["halloween"], "free": True, "featured": True,
     "blurb": "A little round pumpkin with a curly stem. Quick, cute and free."},
    {"file": "rainbowdiamonds", "slug": "rainbow-diamonds", "name": "rainbow diamonds", "type": "loom", "cats": ["rainbow"], "free": True,
     "blurb": "A rainbow diamond band for the bead loom. Free."},
    {"file": "parrot", "design": "parrot", "slug": "rainbow-parrot", "name": "rainbow parrot", "type": "brick stitch", "cats": ["animals", "rainbow"],
     "etsy": "4456758738", "free": True,
     "blurb": "A scarlet macaw in nine colors: red, gold, green, cornflower and a long navy tail on a perch."},
    {"file": "squid", "design": "squid", "slug": "squid-wavy-fringe", "name": "squid (wavy fringe)", "type": "brick stitch", "cats": ["animals", "wavy fringe"],
     "etsy": "4604548842", "free": True,
     "blurb": "A little plum squid with big eyes and long wavy fringe tentacles. The wave comes from the thread, and the pattern shows you how."},
    {"file": "jellyfish", "design": "jellyfish", "slug": "jellyfish", "name": "jellyfish (3 sizes)", "type": "brick stitch", "cats": ["animals", "wavy fringe"],
     "etsy": "4604569492", "free": True,
     "blurb": "A round jellyfish bell with wavy fringe. Small, medium and large, two colorways, all in one PDF."},
    {"file": "sillygoose", "design": "sillygoose", "slug": "silly-goose", "name": "silly goose", "type": "brick stitch", "cats": ["animals"],
     "etsy": "1784926935", "free": True,
     "blurb": "A white goose with an orange beak and feet, framed in black. For the silly geese."},
    {"file": "triceratops", "design": "triceratops", "slug": "triceratops", "name": "triceratops", "type": "brick stitch", "cats": ["animals"],
     "etsy": "1778070364", "free": True,
     "blurb": "A little green triceratops with terra cotta horns and a spotted back."},
    {"file": "omsymbolbrickstitch", "design": "omsymbolbrickstitch", "slug": "om-symbol", "name": "om symbol", "type": "brick stitch", "cats": ["symbols"],
     "etsy": "4456770826", "free": True,
     "blurb": "A black Om on a soft beige ground. Simple and steady."},
    {"file": "magicrainbowmushroom", "design": "magicrainbowmushroom", "slug": "magic-rainbow-mushroom", "pdfs": [("rainbow mushroom", "magicrainbowmushroom"), ("bonus: amanita mushroom", "amanitamuscaria")], "old_pdf": True,  "name": "magic rainbow mushroom", "type": "brick stitch", "cats": ["rainbow"],
     "etsy": "1765666810", "free": True,
     "blurb": "A rainbow cap on a little beige stem. Bright and a little trippy."},
    {"file": "ufo", "design": "ufo", "slug": "flying-saucer", "pdfs": [("yellow beam", "ufo"), ("rainbow beam", "uforainbow")], "old_pdf": True,  "name": "flying saucer", "type": "brick stitch", "cats": ["space", "rainbow"],
     "etsy": "1777788647", "free": True,
     "blurb": "A gray saucer beaming down. Yellow beam or rainbow beam, one PDF each."},
    {"file": "aliens", "slug": "aliens-loom", "pdfs": [("green aliens", "aliens"), ("rainbow aliens", "aliensrainbow")],  "name": "aliens", "type": "loom", "cats": ["space"], "etsy": "1760591136", "free": True,
     "blurb": "A row of little alien heads for the bead loom. Green or rainbow."},
    {"file": "dnarainbow", "slug": "dna-double-helix", "pdfs": [("classic", "dna"), ("rainbow", "dnarainbow")],  "name": "dna double helix", "type": "loom", "cats": ["rainbow", "symbols"], "etsy": "1792298367", "free": True,
     "blurb": "A rainbow double helix bracelet for the bead loom."},
    {"file": "rainbowspirals", "slug": "rainbow-spirals", "name": "rainbow spirals", "type": "loom", "cats": ["rainbow"], "etsy": "1775314125", "free": True,
     "blurb": "Rainbow spirals for the bead loom. Bold and hypnotic."},
    {"file": "rainbowsnake", "slug": "rainbow-snake", "name": "rainbow snake", "type": "loom", "cats": ["rainbow", "animals"], "etsy": "1774234169", "free": True,
     "blurb": "A rainbow snake wave for the bead loom."},
    {"file": "witchhat", "slug": "witch-and-wizard-hats", "pdfs": [("witch hat", "witchhat"), ("wizard hat", "wizardhat")],  "name": "witch hat + wizard hat", "type": "brick stitch", "cats": ["halloween"], "etsy": "1781552260", "free": True,
     "blurb": "Two pointy hats, one listing. A witch hat and a starry wizard hat."},
    {"file": "ghostmoving", "slug": "spooky-ghost", "pdfs": [("still ghost", "ghost"), ("moving ghost", "ghostmoving")],  "name": "spooky ghost", "type": "brick stitch", "cats": ["halloween"], "etsy": "1792859785", "free": True,
     "blurb": "A wavy little ghost mid float."},
    {"file": "jackolantern", "slug": "jack-o-lantern", "name": "jack o' lantern", "type": "brick stitch", "cats": ["halloween"], "etsy": "1788945937", "free": True,
     "blurb": "A grinning jack o' lantern."},
    {"file": "jackolanternwitchhat", "slug": "jack-o-lantern-witch-hat", "name": "jack o' lantern in a witch hat", "type": "brick stitch", "cats": ["halloween"], "etsy": "1781842810", "free": True,
     "blurb": "A jack o' lantern wearing a witch hat. Both Halloween classics at once."},
    {"file": "spookyseason", "slug": "spooky-season", "name": "spooky season", "type": "brick stitch", "cats": ["halloween"], "etsy": "1775414610", "free": True,
     "blurb": "A spooky season set for October."},
]

# the wheel of the year on the land (public version: nothing here gives away where the land is)
MONTHS = [  # year one. what the land does, plus our plans marked as plans. no chores we don't actually do.
    ("jan", "Snow on the meadow. The land rests and we're south for the winter."),
    ("feb", "The deepest cold. Somewhere out there the maples are getting ready."),
    ("mar", "Mud season. The snow pulls back off the meadow."),
    ("apr", "Peepers in the wet spots. First green under last year's grass."),
    ("may", "Back on the land May 1. Leaves out, black flies out."),
    ("jun", "Long days. Everything grows a foot overnight. The plan for 2027: the first garden beds."),
    ("jul", "Fireflies over the meadow. The plan someday: fruit off our own food forest."),
    ("aug", "Hot and green. The goldenrod starts to turn."),
    ("sep", "Goldenrod everywhere. September 2026 is when we got the keys."),
    ("oct", "Peak color, then the leaves come down. Mushrooms after every rain."),
    ("nov", "Bare trees, first frost. We close up and head south for the winter."),
    ("dec", "First real snow. The land sleeps."),
]

# spots on the illustrated map. x, y in the 1000 x 900 drawing. a cartoon, not to scale.
SPOTS = [
    {"id": "meadow", "x": 250, "y": 465, "name": "the meadow", "img": "images/land/meadow.jpg",
     "note": "About half the land is open meadow. In September it's solid goldenrod, and we mow paths through it with a push mower and a scythe."},
    {"id": "woods", "x": 640, "y": 300, "name": "the woods", "img": "images/land/canopy.jpg",
     "note": "The woods run the whole length of the river, so you walk through trees before you ever see water. Old trees, fallen logs, mushrooms after every rain."},
    {"id": "river", "x": 690, "y": 118, "name": "the river", "img": "images/land/creek.jpg",
     "note": "Past the woods, the land runs out at the river. This is the view from the bank in early October."},
    {"id": "track", "x": 468, "y": 510, "name": "the old track", "img": "images/land/track.jpg",
     "note": "One rough dirt track is the only way in. It swings up the side of the meadow to the shed, then turns into a footpath through the woods to the water. Every load of gravel counts."},
    {"id": "beds", "x": 300, "y": 640, "name": "the garden beds", "img": "images/land/storm.jpg",
     "note": "Where the garden beds go in 2027. Right now it's goldenrod, and we're clearing it."},
    {"id": "mycelium", "x": 545, "y": 205, "name": "the mycelium bark", "img": "images/land/roots.jpg",
     "note": "A piece of bark we picked up in the woods. Those white threads are mycelium, the part of a mushroom you never see."},
    {"id": "forest-floor", "x": 395, "y": 190, "name": "the mushroom spot", "img": "images/land/mushroom.jpg",
     "note": "After rain the forest floor puts up mushrooms we're still learning to name."},
    {"id": "house", "x": 340, "y": 380, "name": "the house site (someday)", "img": "images/land/lone-tree.jpg",
     "note": "The house comes later, 2028 or after. We already moved the spot once. That's how it goes."},
]

PHOTOS = [  # (image, caption, crop focus for the 4:5 strip)
    ("images/land/mist-sunrise.jpg", "Fog on the low ground at sunrise.", "center"),
    ("images/land/meadow.jpg", "The meadow, late summer.", "center"),
    ("images/land/creek.jpg", "The river in early October.", "center"),
    ("images/land/storm.jpg", "A storm rolling in over the field.", "center"),
    ("images/land/canopy.jpg", "Looking up in the woods.", "center"),
    ("images/land/mushroom.jpg", "After the rain.", "center"),
    ("images/land/moon-dusk.jpg", "The moon over the meadow at dusk.", "8% 50%"),
    ("images/land/forest-floor.jpg", "The forest floor in October.", "center"),
    ("images/land/lone-tree.jpg", "The lone tree in the field.", "center"),
    ("images/land/roots.jpg", "Mycelium on a piece of bark from the woods.", "center"),
]

# field guide: who lives here (zoom in, guess, tap to see it whole). focus = where the close-up starts.
# add trail cam photos here as they come in. clip = a short silent loop that plays once the card is open (keep the place out of frame).
CRITTERS = [
    {"id": "grasshopper", "img": "images/land/grasshopper.jpg", "focus": "70% 42%", "name": "a grasshopper",
     "note": "Posing on the RV hitch like it owned the place."},
    {"id": "garter", "img": "images/land/snake.jpg", "focus": "57% 60%", "name": "a garter snake",
     "note": "On the gravel. Harmless, and fast."},
    {"id": "monarch", "img": "images/land/monarch.jpg", "focus": "68% 59%", "zoom": 11, "name": "a monarch",
     "note": "On the purple asters in the meadow, in September."},
    {"id": "wasp", "img": "images/land/wasp.jpg", "focus": "64% 46%", "name": "a wasp",
     "note": "Hanging off the RV window."},
    {"id": "toad", "img": "images/land/toad.jpg", "focus": "57% 58%", "name": "a big toad",
     "note": "Sitting still in the grass, sure we couldn't see it."},
    {"id": "caterpillar", "img": "images/land/caterpillar.jpg", "focus": "45% 52%", "name": "a yellow caterpillar",
     "note": "Walking a railing in October. No idea what it turns into."},
    {"id": "woolly-bear", "img": "images/land/woolly-bear.jpg", "focus": "50% 77%", "zoom": 5, "name": "a woolly bear",
     "note": "A present for Daniel in October. It spends the winter frozen solid, then turns into an Isabella tiger moth."},
    {"id": "geese", "img": "images/land/geese.jpg", "focus": "50% 45%", "zoom": 2.5, "name": "canada geese",
     "note": "A V of them heading south in late September. We followed in November."},
    {"id": "raccoon", "img": "images/land/raccoon.jpg", "clip": "images/land/raccoon.mp4", "focus": "75% 43%", "zoom": 5, "name": "a raccoon",
     "note": "The trail cam's first night. It stared at the camera, then ducked under the gate. Whoever walks past next ends up here too."},
]

# field guide: things to find. starts face down with a hint, tap to turn it over.
FINDS = [
    {"id": "goldenrod", "img": "images/land/meadow.jpg", "name": "goldenrod", "hint": "The whole meadow turns this color in September.",
     "note": "Most of the land is goldenrod. It feeds the bees in fall, and it's what we're clearing for the garden."},
    {"id": "mycelium", "img": "images/land/roots.jpg", "name": "mycelium", "hint": "White threads on a piece of bark.",
     "note": "The part of a mushroom you never see. It runs through the dead wood and the soil and holds the woods together."},
    {"id": "white-mushroom", "img": "images/land/mushroom.jpg", "name": "a little white mushroom", "hint": "Pops up in the leaves after rain.",
     "note": "We're not naming it, and we're definitely not eating it."},
    {"id": "moss", "img": "images/land/moss.jpg", "name": "moss on a fallen log", "hint": "Soft and green, all over the fallen logs.",
     "note": "With a tiny mushroom growing out of it. The woods are full of these logs."},
    {"id": "gully", "img": "images/land/forest-floor.jpg", "name": "the gully", "hint": "Fallen trees, rocks and water, deep in the woods.",
     "note": "A little stream cuts through the woods here. Everything is covered in moss."},
    {"id": "canopy", "img": "images/land/canopy.jpg", "name": "the canopy", "hint": "You have to look up for this one.",
     "note": "Tall trees in the back woods. Lie down and look up."},
    {"id": "river", "img": "images/land/creek.jpg", "name": "the river", "hint": "Keep walking through the woods until the trees stop.",
     "note": "The land runs down to the river. This is early October from the bank."},
    {"id": "asters", "img": "images/land/asters.jpg", "name": "new england asters", "hint": "Purple in the meadow, right when the goldenrod is going.",
     "note": "The monarchs stop on these in September to fuel up for the trip south."},
    {"id": "milkweed", "img": "images/land/milkweed.jpg", "name": "common milkweed", "hint": "Pods that split open into white silk in the fall.",
     "note": "The only plant monarch caterpillars eat. We saved a plate of the seeds and threw the rest to the wind."},
    {"id": "turkey-tail", "img": "images/land/turkey-tail.jpg", "name": "turkey tail, we think", "hint": "Thin striped shelves on a mossy log.",
     "note": "A bracket fungus that breaks dead wood back down into soil. We're not experts, so we only look."},
    {"id": "sycamore", "img": "images/land/sycamore.jpg", "name": "a sycamore leaf", "hint": "A leaf bigger than your hand, down by the water.",
     "note": "Sycamores like wet ground by the river. Their leaves get huge."},
    {"id": "bear-sign", "img": "images/land/bear-tree.jpg", "name": "bear sign", "hint": "Torn bark on a dead tree in the woods.",
     "note": "We think a young bear climbed this one. So far we've seen more bear than deer."},
    {"id": "red-maple", "img": "images/land/red-maple.jpg", "name": "red maple", "hint": "The first tree to go red in the fall.",
     "note": "This leaf still had frost on it. Red maples turn early and they turn loud."},
    {"id": "honey-mushroom", "img": "images/land/honey-mushroom.jpg", "name": "honey mushrooms, we think", "hint": "Tan clusters on an old stump in October.",
     "note": "They spread under the bark in black cords. They have poisonous lookalikes, so we leave them be."},
    {"id": "wild-apple", "img": "images/land/wild-apple.jpg", "name": "wild apples", "hint": "Small sour apples on an old tree nobody prunes.",
     "note": "Better than the store, Chad says. The deer get whatever falls."},
    {"id": "red-belted-conk", "img": "images/land/red-belted-conk.jpg", "name": "red belted conk", "hint": "A hard shelf with a red band, on a hemlock.",
     "note": "It adds a new layer every year and slowly turns the tree back into soil."},
    {"id": "sumac", "img": "images/land/sumac.jpg", "name": "staghorn sumac", "hint": "Fuzzy red seed heads that hang on all winter.",
     "note": "Birds eat them late in winter. We picked some in September for sumac lemonade."},
    {"id": "antler-shed", "img": "images/land/antler-shed.jpg", "name": "an antler shed", "hint": "Bone white, half hidden in the brush.",
     "note": "Bucks drop them every winter. Mice chew the old ones, so a whole one is lucky."},
    {"id": "puffballs", "img": "images/land/puffballs.jpg", "name": "little puffballs, we think", "hint": "Little round mushrooms lined up on a log.",
     "note": "When they're ripe, a tap sends up a puff of spores. We only poke them."},
    {"id": "highbush-cranberry", "img": "images/land/highbush-cranberry.jpg", "name": "highbush cranberry", "hint": "Red berry clusters that hang on into winter.",
     "note": "A viburnum, not a real cranberry. We still need to work out if it's the native one."},
    {"id": "aspen", "img": "images/land/aspen.jpg", "name": "an aspen leaf", "hint": "A round yellow leaf that shakes in any breeze.",
     "note": "Flat stems make them quake. Quaking or bigtooth, we'll check in spring."},
    {"id": "hemlock", "img": "images/land/hemlock.jpg", "name": "eastern hemlock", "hint": "Look straight up in the dark part of the woods.",
     "note": "Short flat needles with two white stripes underneath. Most of our evergreens are these, not pine."},
    {"id": "lichen", "img": "images/land/lichen.jpg", "name": "lichen", "hint": "Pale and crinkly, all over an old log.",
     "note": "A fungus and an alga living together. They grow slowly and like clean air."},
    {"id": "frost", "img": "images/land/frost.jpg", "name": "frost on the goldenrod", "hint": "The meadow turns white on a cold morning.",
     "note": "The first hard frost turned the goldenrod white. We started calling it icerod."},
    {"id": "blackberry", "img": "images/land/blackberry.jpg", "name": "wild blackberries", "hint": "The prickers. You find them with your legs first.",
     "note": "Ripe in late summer, if the birds don't get there first."},
    {"id": "fern", "img": "images/land/fern.jpg", "name": "a fern gone gold", "hint": "An orange clump growing out of a stump.",
     "note": "Ferns are older than flowers. This one turns gold in late October and comes back green in spring."},
    {"id": "dames-rocket", "img": "images/land/dames-rocket.jpg", "name": "dame's rocket", "hint": "Purple flowers in the fern field in May.",
     "note": "Pretty and sweet at night, but not native. Four petals, so it isn't phlox."},
    {"id": "gilled-shelf", "img": "images/land/gilled-shelf.jpg", "name": "a shelf fungus with gills", "hint": "Look up a dead tree in the woods.",
     "note": "Most shelf fungi have pores underneath. This one has gills, so we're still working on a name."},
    {"id": "hornet-nest", "img": "images/land/hornet-nest.jpg", "name": "an old hornet nest", "hint": "Gray paper comb, empty by fall.",
     "note": "Chewed wood, built in layers. Only the new queens make it through winter, and never in the old nest."},
]

# field guide tags (Nov 13, when the guide moved onto the land page). every find has one kind, for the row of buttons.
FG_KIND = {
    "plants": ["goldenrod", "moss", "asters", "milkweed", "sumac", "highbush-cranberry", "blackberry", "fern", "dames-rocket"],
    "trees": ["canopy", "sycamore", "red-maple", "wild-apple", "aspen", "hemlock"],
    "mushrooms": ["mycelium", "white-mushroom", "turkey-tail", "honey-mushroom", "red-belted-conk", "puffballs", "lichen", "gilled-shelf"],
    "signs": ["gully", "river", "bear-sign", "antler-shed", "frost", "hornet-nest"],
}
FG_CHIPS = [("all", "everything"), ("critters", "critters"), ("plants", "plants"), ("trees", "trees"), ("mushrooms", "mushrooms"), ("signs", "signs + places")]
# which cards a spot on the map points to, and which a month on the wheel points to. ONLY what a card's own words say
# ("in the meadow", "in October"). nothing here is a guess: a card with no place or month in its words is simply not listed.
FG_AT = {
    "meadow": ["goldenrod", "asters", "monarch", "frost"],
    "woods": ["canopy", "gully", "hemlock", "moss", "bear-sign", "gilled-shelf"],
    "river": ["river", "sycamore"],
    "beds": ["goldenrod"],
    "mycelium": ["mycelium"],
    "forest-floor": ["white-mushroom"],
}
FG_MONTHS = {
    "jan": ["antler-shed"], "feb": ["sumac"], "may": ["dames-rocket"], "aug": ["blackberry"],
    "sep": ["goldenrod", "asters", "monarch", "geese", "sumac"],
    "oct": ["red-maple", "honey-mushroom", "fern", "woolly-bear", "caterpillar", "river"],
    "nov": ["frost"], "dec": ["highbush-cranberry"],
}
def fg_names(ids):
    """[id, name] pairs for links to cards, checked against the cards that exist"""
    names = {c["id"]: c["name"] for c in CRITTERS + FINDS}
    return [[i, names[i]] for i in ids]

TOHO = [  # bead lab palette: Toho 11/0 frosted colors from the published patterns
    ("jet", "#262422"), ("white", "#f8f7f2"), ("light beige", "#e6d9bd"), ("egg shell", "#f1e6cf"), ("gray", "#b9b9b6"),
    ("dark gray", "#8f8f8d"), ("pepper red", "#b8342c"), ("oxblood", "#5b2a27"), ("terra cotta", "#b04a2c"),
    ("sunset orange", "#e5502a"), ("cantaloupe", "#ef7d22"), ("sunshine", "#f2c81f"), ("mint green", "#4bae57"),
    ("pine green", "#2f6f43"), ("cornflower", "#6f95d3"), ("navy", "#3b3ca0"), ("antique purple", "#6b4458"),
    ("soft mauve", "#b391a6"), ("shell pink", "#dcbdbd"),
]

e = html.escape
TODAY = datetime.date.today().isoformat()

def ver(rel):
    """short content hash, so browsers pick up a changed style.css or script right away"""
    import hashlib
    return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()[:8]

def listing(id_):
    return f"https://www.etsy.com/listing/{id_}"

# ---------------- pictures: phone sized copies, made when the site is built ----------------
# A phone shows most photos 165 to 350 pixels wide, so it has no use for a 1280 wide file. Every picture gets smaller WebP copies in
# images/r/ and pic() writes the <picture> tag that offers them. The original stays as the fallback for a browser with no WebP.
# Where the page shows a picture cut to a shape (a square card, a 4:5 strip), the copy is cut to that shape first, so no bytes
# are spent on the part that's cropped away, and a wide photo in a tall frame still comes out sharp.
LADDER = (240, 360, 480, 600, 720)     # copy widths. past these, the picture's own full width is offered, as a WebP

def image_size(rel, _seen={}):
    """(width, height) of a jpg, png or webp in the site folder, read from the file's header"""
    if rel in _seen: return _seen[rel]
    b = (ROOT / rel).read_bytes()
    size = None
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        size = struct.unpack(">II", b[16:24])
    elif b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        kind = b[12:16]
        if kind == b"VP8 ": size = tuple(v & 0x3fff for v in struct.unpack("<HH", b[26:30]))
        elif kind == b"VP8L": n = struct.unpack("<I", b[21:25])[0]; size = ((n & 0x3fff) + 1, ((n >> 14) & 0x3fff) + 1)
        elif kind == b"VP8X": size = (int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1)
    elif b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF: i += 1; continue
            m = b[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):       # a start of frame marker: height, then width
                h, w = struct.unpack(">HH", b[i + 5:i + 9]); size = (w, h); break
            if m == 0xFF: i += 1; continue
            if m in (0x00, 0x01, 0xD8) or 0xD0 <= m <= 0xD7: i += 2; continue
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    if not size: raise ValueError(f"can't read the size of {rel}")
    _seen[rel] = size
    return size

def crop_box(rel, shape, pos=(50, 50)):
    """(x, y, w, h) of the part of a picture that css `object-fit: cover` shows in a frame of that shape. shape = (wide, tall), pos = object-position in percent."""
    w0, h0 = image_size(rel)
    if not shape: return 0, 0, w0, h0
    r = shape[0] / shape[1]
    if w0 / h0 > r: w = round(h0 * r); return round((w0 - w) * pos[0] / 100), 0, w, h0
    h = round(w0 / r); return 0, round((h0 - h) * pos[1] / 100), w0, h

def variant(rel, w, shape=None, pos=(50, 50)):
    """site path of the w pixel wide WebP copy of a picture (cut to `shape` first, if given). made on first use, and again when the original changes."""
    src = ROOT / rel
    x, y, cw, ch = crop_box(rel, shape, pos)
    whole = (cw, ch) == image_size(rel)
    if rel.endswith(".webp") and whole and w >= cw: return rel             # already a WebP, and no smaller copy is wanted
    stem = pathlib.Path(rel).with_suffix("")
    stem = stem.relative_to("images") if stem.parts[0] == "images" else stem
    cut = "" if whole else f"-{shape[0]}x{shape[1]}" + ("" if tuple(pos) == (50, 50) else f"-at{pos[0]}-{pos[1]}")
    out_rel = f"images/r/{stem.as_posix()}-{w}{cut}.webp"
    out = ROOT / out_rel
    if not out.exists() or src.stat().st_mtime > out.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        crop = [] if whole else ["-crop", str(x), str(y), str(cw), str(ch)]
        size = ["-resize", str(w), "0"] if w < cw else []
        subprocess.run(["nice", "-n", "15", "cwebp", "-quiet", "-q", "78" if w <= 240 else "72", "-m", "6", "-sharp_yuv", "-metadata", "none",
                        *crop, *size, str(src), "-o", str(out)], check=True)
    return out_rel

def widths(rel, slot, shape=None, pos=(50, 50)):
    """the copy widths worth offering for a picture shown `slot` css pixels wide: the one that's sharp on a good screen, and the one below it"""
    cw = crop_box(rel, shape, pos)[2]
    have = [w for w in LADDER if w < cw] + [cw]
    top = next((i for i, w in enumerate(have) if w >= slot * 1.8), len(have) - 1)       # 1.8 dots per css pixel is sharp to the eye on a phone held in a hand
    return have[max(top - 1, 0):top + 1]

def pic(base, rel, alt, slot=360, cls="", lazy=True, style="", extra="", shape=None, pos=(50, 50), hold=False):
    """<picture> for a photo. slot = how wide it's shown in css pixels: one number, or (on a phone, on a computer).
    shape = (wide, tall) when the css cuts it to a frame of that shape with object-fit: cover, pos = its object-position in percent.
    hold = don't fetch anything yet: the addresses go in data- attributes and a script fills them in when the picture is wanted.
    The <img> inside keeps its class, so the css that styles an img still applies (style.css sets picture to display: contents)."""
    phone, desk = slot if isinstance(slot, tuple) else (slot, slot)
    w0, h0 = image_size(rel)
    srcset = lambda ws: ", ".join(f"{base}{variant(rel, w, shape, pos)} {w}w" for w in ws)
    wp, wd = widths(rel, phone, shape, pos), widths(rel, desk, shape, pos)
    d = "data-" if hold else ""
    if wp == wd:
        sources = f'<source type="image/webp" {d}srcset="{srcset(wp)}" sizes="(max-width: 760px) {phone}px, {desk}px">'
    else:
        sources = (f'<source type="image/webp" media="(max-width: 760px)" {d}srcset="{srcset(wp)}" sizes="{phone}px">'
                   f'<source type="image/webp" {d}srcset="{srcset(wd)}" sizes="{desk}px">')
    attrs = (f' class="{cls}"' if cls else "") + f' {d}src="{base}{rel}" alt="{e(alt)}" width="{w0}" height="{h0}"'
    attrs += (' loading="lazy"' if lazy else ' fetchpriority="high"') + ' decoding="async"' + (f' style="{style}"' if style else "") + extra
    return f"<picture>{sources}<img{attrs}></picture>"

# ---------------- pattern data from the design files ----------------

def slug(p): return p.get("slug") or p["file"]

def design(p):
    if not p.get("design"): return None
    f = PATTERN_SRC / p["design"] / f'{p["design"]}.json'
    return json.loads(f.read_text()) if f.exists() else None

def pattern_img(p, kind="hero"):
    """site path of the pattern image. hero = 4:3 chart art, card = square."""
    if (ROOT / f"images/patterns/{slug(p)}.jpg").exists():
        return f"images/patterns/{slug(p)}.jpg"
    return f"assets/{p['file']}.jpg"

def old_card(p, dst):
    """4:3 stand-in for patterns not redone yet: the old square picture framed on wavy cream + name label,
    so it matches the v2 heroes. replaced automatically once the pattern gets a design + hero."""
    import base64, tempfile
    W, H, S = 1400, 1050, 740
    b64 = lambda f, t: f"data:{t};base64," + base64.b64encode(pathlib.Path(f).read_bytes()).decode()
    waves = "".join(f'<path d="M0 {y} C350 {y-28} 700 {y+28} 1050 {y} S1400 {y-20} 1400 {y-20}" fill="none" stroke="#514f4c" stroke-opacity="0.09" stroke-width="2"/>'
                    for y in range(60, H, 115))
    x, y = (W - S) / 2, 52
    pic = b64(ROOT / f"assets/{p['file']}.jpg", "image/jpeg")
    name, sub = f'{p["name"]} pattern', f'{p["type"]} · {"free pdf" if p.get("free") else "pdf"}'
    font = pathlib.Path.home() / "Library/Fonts/FrauncesSOS-SemiBold.ttf"
    tw = int(subprocess.run(["magick", "-font", str(font), "-pointsize", "38", f"label:{name}", "-format", "%w", "info:"],
                            capture_output=True, text=True).stdout or len(name) * 17)
    pw = max(tw, len(sub) * 10.5) + 140
    px, py = (W - pw) / 2, 852
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}">'
           '<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#33351f" flood-opacity="0.25"/></filter>'
           f'<clipPath id="r"><rect x="{x}" y="{y}" width="{S}" height="{S}" rx="14"/></clipPath></defs>'
           f'<rect width="{W}" height="{H}" fill="#fff3d9"/>{waves}'
           f'<rect x="{x-12}" y="{y-12}" width="{S+24}" height="{S+24}" rx="20" fill="#fffaf0" filter="url(#sh)"/>'
           f'<image xlink:href="{pic}" x="{x}" y="{y}" width="{S}" height="{S}" clip-path="url(#r)"/>'
           f'<rect x="{px}" y="{py}" width="{pw}" height="106" rx="16" fill="#33351f" filter="url(#sh)"/>'
           f'<image xlink:href="{b64(ROOT / "images/mark-cream.svg", "image/svg+xml")}" x="{px+24}" y="{py+14}" width="64" height="78"/>'
           f'<text x="{px+108}" y="{py+56}" font-family="Fraunces SOS" font-weight="600" font-size="38" fill="#fff4d9">{html.escape(name)}</text>'
           f'<text x="{px+110}" y="{py+86}" font-family="Courier Prime" font-weight="700" font-size="17" letter-spacing="1" fill="#d4a12a">{html.escape(sub)}</text></svg>')
    with tempfile.TemporaryDirectory() as t:
        pathlib.Path(f"{t}/c.svg").write_text(svg)
        subprocess.run(["rsvg-convert", f"{t}/c.svg", "-o", f"{t}/c.png"], check=True)
        subprocess.run(["magick", f"{t}/c.png", "-strip", "-quality", "82", str(dst)], check=True)

def copy_pattern_images():
    out = ROOT / "images/patterns"; out.mkdir(parents=True, exist_ok=True)
    for p in PATTERNS:
        dst = out / f"{slug(p)}.jpg"
        if not p.get("design"):
            src = ROOT / f"assets/{p['file']}.jpg"
            if src.exists() and (not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime):
                old_card(p, dst)
            continue
        src = PATTERN_SRC / p["design"] / "UPLOAD TO ETSY/1 hero.jpg"
        if src.exists() and (not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime):
            subprocess.run(["magick", str(src), "-resize", "1400x1050", "-strip", "-quality", "80", str(dst)], check=True)

def pdfs(p):
    """[(label, file)] for every pdf this pattern has"""
    return p.get("pdfs") or [(p["name"], p["file"])]

def facts(p):
    d = None if p.get("old_pdf") else design(p)
    rows = []
    rows.append(("stitch", p["type"]))
    rows.append(("beads", "size 11/0 round seed beads (toho codes in the legend)" if d else "size 11/0 seed beads"))
    if d:
        v = d["variants"]
        cols = d["colorways"][0]["colors"]
        rows.append(("colors", f"{len(cols)}"))
        if len(v) > 1: rows.append((d.get("variant_kind", "sizes"), ", ".join(x["label"] for x in v)))
        info = d.get("info", {})
        for k in ("size", "time", "level"):
            if info.get(k): rows.append((k, info[k]))
    rows.append(("format", f'{len(pdfs(p))} pdfs, free download' if len(pdfs(p)) > 1 else "pdf, free download"))
    rows.append(("price", "free. tip if you like"))
    return rows

# ---------------- page parts ----------------

# The italic is only ever used at one weight with no softness, so it's asked for that way: 42 KB instead of 149.
# (Asking for a narrower range of the upright one doesn't make its file any smaller. Pinning an axis to one value does.)
FONTS = ("https://fonts.googleapis.com/css2?family=Courier+Prime:wght@400;700"
         "&family=Fraunces:ital,opsz,wght,SOFT@0,9..144,300..800,0..100;1,9..144,400,0&family=Work+Sans:wght@400;500;600&display=swap")
# Runs in the head, before anything is drawn. data-app = this page is open inside an app's own little browser (the tip about that shows).
# data-from="pin" = they came from Pinterest, so the first screen offers the jewelry and the patterns instead of the films.
WHO_JS = ('var U=navigator.userAgent,A=/Instagram/.test(U)?"instagram":/FBAN|FBAV/.test(U)?"facebook":/musical_ly|Bytedance|TikTok/i.test(U)?"tiktok":'
          '/Pinterest/.test(U)?"pinterest":"";if(A)R.dataset.app=A;if(A==="pinterest"||/pinterest\\./i.test(document.referrer))R.dataset.from="pin";')

def head(title, desc, base, path, noindex=False, jsonld=None, image=None, extra_head="", body_class=""):
    canonical = SITE + "/" + path
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    img = image or f"{SITE}/images/og-sameoldsamsara.jpg"
    gverify = f'<meta name="google-site-verification" content="{e(GOOGLE_VERIFY)}">\n' if GOOGLE_VERIFY else ""
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>\n' for j in (jsonld or []))
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="day">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
{gverify}<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#4f5232">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Same Old Samsara">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{base}favicon/favicon-96x96.png" sizes="96x96">
<link rel="icon" type="image/svg+xml" href="{base}favicon/favicon.svg">
<link rel="shortcut icon" href="{base}favicon/favicon.ico">
<link rel="apple-touch-icon" sizes="180x180" href="{base}favicon/apple-touch-icon.png">
<link rel="manifest" href="{base}favicon/site.webmanifest">
<link rel="alternate" type="text/plain" title="llms.txt" href="{base}llms.txt">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{base}style.css?v={ver('style.css')}">
<script>var R=document.documentElement;R.classList.add("js");setTimeout(function(){{if(!window.SOS_READY)R.classList.remove("js");}},3000);try{{var t=localStorage.getItem("sos_theme");if(t==="night"||t==="day")R.dataset.theme=t;}}catch(_){{}}{WHO_JS}</script>
<style>:root{{--ring-url:url("{base}images/ring-norules-pepper.svg");--mark-url:url("{base}images/mark-pepper.svg");}}</style>
{extra_head}{ld}</head>
<body{f' class="{body_class}"' if body_class else ''}>
<a class="skip" href="#main">skip to the good part</a>
"""

# the menu is the walk's stops, in the walk's order. follow along is left out (it's in every footer).
# the road goes last: it leads out to the pneuma nomads page, the way the walk's last stop does.
NAV = [("films", "films/"), ("make", "make/"), ("wear", "wear/"), ("the land", "land/"), ("say hi", "say-hi/"), ("the road", "road/")]
# the field guide lives on the land page since Nov 13, so the menu has one link for both. the walk still has both stops:
# the river goes to the top of the land page, the log with the raccoon goes to the field guide part of it.

def nav(base, here=""):
    def link(t, h):
        ext = h.startswith("http")
        href = h if ext else base + h
        cur = ' aria-current="page"' if h == here else ""
        tgt = ' target="_blank" rel="noopener"' if ext else ""
        if t.startswith("the "): t = f'<span class="the">the </span>{t[4:]}'       # on a phone "the land" is "land", so seven words fit on one line
        return f'<a href="{href}"{cur}{tgt}>{t}</a>'
    items = "".join(link(t, h) for t, h in NAV)
    return f"""<header class="top"><div class="wrap top-in">
  <a class="brand" href="{base}index.html" aria-label="same old samsara, home"><i class="mark" aria-hidden="true"></i><span>same old samsara.</span></a>
  <nav class="links" aria-label="sections">{items}</nav>
  <button class="sky" type="button" aria-label="switch day or night" title="day or night"><span class="sun" aria-hidden="true"></span></button>
</div></header>
"""

def almanac_strip():
    return """<div class="almanac" data-almanac>
  <div><span class="label">today on the land</span><strong data-a="day">&nbsp;</strong></div>
  <div><span class="label">the moon</span><strong><i class="moon" data-a="moonicon" aria-hidden="true"></i><span data-a="moon">&nbsp;</span></strong></div>
  <div><span class="label">sunrise · sunset</span><strong data-a="sun">&nbsp;</strong></div>
  <div><span class="label">the season</span><strong data-a="season">&nbsp;</strong></div>
</div>"""

def section_head(title, sub=""):
    return f"""<div class="shead reveal"><h2>{e(title)}</h2>{f'<span class="label sub">{e(sub)}</span>' if sub else ''}</div>"""

def inapp_tip():
    """one line that only shows inside the Instagram, TikTok, Facebook or Pinterest app, where YouTube and Etsy don't know who you are"""
    return '<p class="label inapp">inside an app? youtube and etsy work better in your own browser. tap the ⋯ menu, then "open in browser".</p>'

def yt_embed(ep, base, slot=(330, 640), lazy=True):
    """an episode's picture with a play button. youtube itself only loads when someone presses play (js/site.js)."""
    return f"""<button class="yt" type="button" data-id="{ep['id']}" aria-label="play {e(ep['title'])}">
  {pic(base, ep['img'], f"{ep['title']}, thumbnail", slot, lazy=lazy)}
  <span class="play" aria-hidden="true"></span><span class="len label">{ep['len']}</span>
</button>"""

# the one way the series is described, everywhere
DOC_LINE = "A documentary about our first year out here. Episode 1 starts at the very beginning, when we first stepped onto the land."
FILMS_NEXT = "Season 1 is complete, 11 episodes. Season 2 starts in 2027."     # only llms.txt uses this. update it when season 2 starts
MONTH_NAMES = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]

def month_of(iso):
    y, m, _ = iso.split("-")
    return f"{MONTH_NAMES[int(m) - 1]} {y}"

def ep_no(x): return x["label"].split(" · ")[-1]          # "episode 4"
def watch(x): return f"https://www.youtube.com/watch?v={x['id']}"

def episode_list(base, eps, blurbs=False):
    """a row per episode: little picture, number and length, title, the month it came out"""
    rows = "".join(f"""<a class="ep reveal" href="{watch(x)}" target="_blank" rel="noopener">
      {pic(base, x['img'], "", 120)}
      <div><span class="label">{e(ep_no(x))} · {x['len']}</span><h3>{e(x['title'])}</h3><span class="label when">{month_of(x['date'])}</span>{f'<p>{e(x["blurb"])}</p>' if blurbs else ''}</div></a>""" for x in eps)
    return f'<div class="eps">{rows}</div>'

def film_main(base, lazy=True):
    """the newest episode, big, with the way in for someone new right beside it"""
    ep = EPISODES[0]
    return f"""<div class="film-main">{yt_embed(ep, base, lazy=lazy)}
    <div class="film-meta"><span class="label">newest · {e(ep_no(ep))} · {month_of(ep['date'])}</span><h3>{e(ep['title'])}</h3><p>{e(ep['blurb'])}</p>
      <div class="btns"><a class="btn solid" href="{watch(EPISODES[-1])}" target="_blank" rel="noopener">start at episode 1</a>
      <a class="btn" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">subscribe</a></div>
      {inapp_tip()}</div>
  </div>"""

def wheel_block():
    data = json.dumps([{"m": m, "note": n, "look": fg_names(FG_MONTHS.get(m, []))} for m, n in MONTHS])
    return f"""<div class="wheel-wrap reveal">
  <div class="wheel" id="wheel" data-months='{e(data)}' role="group" aria-label="the wheel of the year"></div>
  <div class="wheel-note"><span class="label" id="wheel-m">this month</span><p id="wheel-text"></p>
  <p class="label look" id="wheel-look" hidden></p>
  <p class="label hint">tap a month to see what the land is doing. this is year one, so we're still learning.</p></div>
</div>"""

def map_block(base):
    pins = "".join(f"""<button class="pin" type="button" style="left:{s['x']/10}%;top:{s['y']/9}%" data-spot="{s['id']}" aria-label="{e(s['name'])}"><span></span></button>""" for s in SPOTS)
    small = lambda rel: ", ".join(f"{base}{variant(rel, w, (4, 3))} {w}w" for w in widths(rel, 330, (4, 3)))
    panels = json.dumps({s["id"]: {"name": s["name"], "note": s["note"], "img": base + s["img"], "set": small(s["img"]), "found": fg_names(FG_AT.get(s["id"], []))} for s in SPOTS})
    return f"""<div class="map reveal">
  <div class="map-art">{land_svg()}{pins}</div>
  <aside class="map-card" id="map-card" data-spots='{e(panels)}' aria-live="polite">
    {pic(base, SPOTS[0]['img'], "", 330, shape=(4, 3), extra=' id="map-img"')}
    <span class="label">a spot on the land</span><h3 id="map-name">{e(SPOTS[0]['name'])}</h3><p id="map-note">{e(SPOTS[0]['note'])}</p>
    <p class="label found" id="map-found" hidden></p>
  </aside>
  <p class="label map-foot">a cartoon, not to scale.</p>
</div>"""

def land_svg():
    """a hand-drawn style map of the land: an L, woods along the river, the track up the meadow. a cartoon, not to scale."""
    import random
    r = random.Random(4)
    # rough outlines, only used to scatter trees and grass
    land = [(70, 540), (395, 70), (770, 185), (450, 610), (630, 730), (450, 870)]
    woods = [(215, 330), (395, 70), (770, 185), (450, 610), (470, 590), (510, 500), (530, 420), (470, 320), (400, 300), (300, 290)]
    path = [(495, 245), (540, 190), (590, 135)]  # keep the footpath and the shed clear of trees
    spots = [(s["x"], s["y"]) for s in SPOTS]
    def inside(poly, x, y):
        hit = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): hit = not hit
        return hit
    def near(pts, x, y, d): return any((x - a) ** 2 + (y - b) ** 2 < d * d for a, b in pts)
    def tree(x, y, s, cls="tree"):
        return f'<path d="M{x:.0f},{y:.0f} l{-s/2:.1f},{s:.1f} h{s:.1f} z M{x:.0f},{y+s:.0f} v6" class="{cls}"/>'
    trees = ""
    for _ in range(420):
        x, y = r.uniform(200, 780), r.uniform(70, 610)
        if not inside(woods, x, y) or near(path + spots, x, y + 10, 26): continue
        trees += tree(x, y, r.uniform(14, 24))
    # the woods carry on past our lines, on both sides of us along the water
    for _ in range(90):
        x, y = r.uniform(120, 1000), r.uniform(60, 560)
        if inside(land, x, y) or y < 40 + (x - 300) * 0.32 + 30 or (x > 780 and y < 340 + (x - 780) * 0.05 and y < 170 + (x - 780) * 0.8): continue
        if x > 560 and y > 430: continue
        if x < 300 and y > 320: continue
        if near([(860, 470)], x, y, 75): continue
        trees += tree(x, y, r.uniform(12, 18), "tree far")
    grass = ""
    for _ in range(190):
        x, y = r.uniform(70, 630), r.uniform(280, 870)
        if not inside(land, x, y) or inside(woods, x, y) or near(spots, x, y, 22) or near([(165, 515), (205, 515), (245, 515)], x, y, 34): continue
        grass += f'<path d="M{x:.0f},{y:.0f} q2,-9 5,-12 M{x+4:.0f},{y:.0f} q1,-7 -2,-10" class="grass"/>'
    return f"""<svg class="land" viewBox="0 0 1000 900" role="img" aria-label="an illustrated map of the land, shaped like a rough L: meadow at the bottom, woods running along the river at the top, and the old track coming in off the road and up the side of the meadow">
  <defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="8" class="hatch"/></pattern></defs>
  <path class="road" d="M380,910 C420,900 450,890 480,870 C540,825 600,785 655,745 C720,700 850,625 1005,590"/>
  <path class="edge" d="M70,540 C160,420 290,210 395,70 C520,95 650,135 770,185 C660,330 560,470 450,610 C510,650 570,690 630,730 C570,780 510,825 450,870 C320,760 190,650 70,540 Z"/>
  <path class="woods-tint" d="M215,330 C260,270 340,160 395,70 C520,95 650,135 770,185 C660,330 560,470 450,610 C458,604 465,596 470,590 C490,560 505,530 510,500 C520,470 532,445 530,420 C515,380 495,345 470,320 C445,303 420,298 400,300 C365,288 330,285 300,290 C270,300 240,315 215,330 Z"/>
  <path class="woods" d="M215,330 C260,270 340,160 395,70 C520,95 650,135 770,185 C660,330 560,470 450,610 C458,604 465,596 470,590 C490,560 505,530 510,500 C520,470 532,445 530,420 C515,380 495,345 470,320 C445,303 420,298 400,300 C365,288 330,285 300,290 C270,300 240,315 215,330 Z" fill="url(#hatch)"/>
  {trees}{grass}
  <path class="river" d="M262,-10 C310,30 355,45 395,58 C520,85 660,120 775,172 C850,205 905,265 1010,285"/>
  <path class="river thin" d="M262,-10 C310,30 355,45 395,58 C520,85 660,120 775,172 C850,205 905,265 1010,285"/>
  <path class="track" d="M607,778 C560,750 470,730 425,695 C405,675 420,625 440,570 C455,530 480,490 490,450 C495,410 490,380 480,350 C470,320 458,300 450,285 C460,262 475,250 495,245"/>
  <path class="trail" d="M495,245 C510,225 525,205 540,190 C560,170 575,152 590,135"/>
  <g class="shed" transform="translate(495,236)"><path d="M-13,0 L0,-12 L13,0 V13 H-13 Z"/></g>
  <rect class="bed" x="255" y="600" width="90" height="16" rx="3"/><rect class="bed" x="255" y="625" width="90" height="16" rx="3"/><rect class="bed" x="255" y="650" width="90" height="16" rx="3"/>
  <circle class="house" cx="340" cy="380" r="22"/>
  <g class="rose" transform="translate(860,470)"><circle r="34"/><path d="M0,-44 L7,0 L0,44 L-7,0 Z"/><text y="-50">n</text></g>
  <text class="mapword" x="205" y="520">goldenrod</text><text class="mapword" x="860" y="150">the river</text><text class="mapword" x="830" y="670">the road</text>
</svg>"""

def has_page(p): return bool(p.get("free") or p.get("live"))

def patterns_grid(base, items, show_filters=True):
    cards = []
    for p in items:
        tags = " ".join(c.replace(" ", "-") for c in p["cats"]) + " " + p["type"].replace(" ", "-") + (" free" if p.get("free") else "")
        pill = '<span class="pill free">free pdf</span>'
        cards.append(f"""<a class="pcard reveal" href="{base}patterns/{slug(p)}/" data-tags="{tags}" data-name="{e(p['name'])}">
      <div class="pimg">{pic(base, pattern_img(p), f"{p['name']} {p['type']} beading pattern", (170, 260))}</div>
      <div class="pmeta"><h3>{e(p['name'])}</h3>{pill}</div><span class="label">{e(p['type'])}</span>
    </a>""")
    filt = ""
    if show_filters:
        f = [("all", "all"), ("brick-stitch", "brick stitch"), ("loom", "loom"), ("animals", "animals"), ("rainbow", "rainbow"),
             ("wavy-fringe", "wavy fringe"), ("space", "space"), ("symbols", "symbols"), ("christmas", "christmas"), ("halloween", "halloween")]
        btns = "".join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>' for k, t in f)
        filt = f"""<div class="pfilters"><input type="search" id="psearch" placeholder="search patterns" aria-label="search patterns">
  <div class="chips" role="group" aria-label="filter patterns">{btns}</div></div>"""
    return filt + f'<div class="pgrid" id="pgrid">{"".join(cards)}</div>'

FOLLOW = [("youtube", YT, "the films"), ("instagram", IG, "the land + what we're making"), ("tiktok", TT, "short clips"), ("pinterest", PIN, "jewelry + patterns")]

def follow_block():
    cards = "".join(f'<a href="{u}" target="_blank" rel="noopener"><strong>{n}</strong><span class="label">{d}</span></a>' for n, u, d in FOLLOW)
    return f'<div class="follow reveal">{cards}</div>'

def footer(base):
    follow = "".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u, _ in FOLLOW)
    links = [("films", "films/"), ("make", "make/"), ("patterns", "patterns/"), ("design your own", "bead-lab/")]
    if len(RECIPES) >= 3: links.append(("recipes", "recipes/"))          # one recipe isn't a section yet. it's still on the make page
    links += [("wear", "wear/"), ("the land", "land/"), ("the road", "road/"), ("about", "about/"), ("say hi", "say-hi/")]
    site = "".join(f'<a href="{base}{h}">{t}</a>' for t, h in links)
    return f"""<footer class="foot"><div class="wrap">
  <div class="foot-ring" aria-hidden="true"></div>
  <p class="tagline">the same old cycle.</p>
  <nav class="foot-follow" aria-label="follow along"><span class="label">follow along</span>{follow}</nav>
  <nav class="foot-links" aria-label="every page">{site}<a href="{NEWSLETTER}" target="_blank" rel="noopener">newsletter</a></nav>
  <p class="label">winters we travel as <a href="{PN}">pneuma nomads</a>. &copy; <span id="foot-year">2026</span> same old samsara.</p>
</div></footer>
<script src="{base}js/site.js?v={ver('js/site.js')}" defer></script>
</body>
</html>
"""

def page(title, desc, base, path, body, here="", noindex=False, jsonld=None, image=None, extra_js="", extra_head="", body_class=""):
    return (head(title, desc, base, path, noindex, jsonld, image, extra_head, body_class) + nav(base, here)
            + f'<main id="main">{body}</main>' + extra_js + footer(base))

# ---------------- pages ----------------

ORG = {
    "@context": "https://schema.org", "@type": "Organization", "name": "Same Old Samsara", "url": SITE + "/",
    "logo": SITE + "/favicon/web-app-manifest-512x512.png",
    "description": "Same Old Samsara is the creative outlet of Chad and Daniel: a documentary about building a homestead on 34 acres in Central New York, handmade beaded jewelry, and brick stitch and bead loom patterns.",
    "sameAs": [YT, IG, TT, PIN, SHOP, DIGITALS],
}

# ---------------- the walk: the home page as a loop trail (walk/, made up ground) ----------------
# One stop per part of the site. Order = the order you meet them on the trail. The 3D picture is drawn by walk/walk.js.
# Every stop is real html, so the links work with scripts off, in a screen reader, and when a browser can't draw the world.

# decides, before anything is painted, whether this device gets the moving world or the plain page (the road page uses it too)
WALK_SWITCH = """<script>(function(){{var d=document.documentElement,q=location.search,gl=false,calm=false;try{{gl=!!document.createElement("canvas").getContext("webgl2");calm=matchMedia("(prefers-reduced-motion: reduce)").matches;}}catch(_){{}}var on=gl&&!/[?&]plain\\b/.test(q)&&(!calm||/[?&]walk\\b/.test(q));d.classList.add(on?"walk-on":"walk-plain");if(gl&&!on)d.classList.add("walk-can");if(on)setTimeout(function(){{if(!window.SOS_WALK){{d.classList.remove("walk-on");d.classList.add("walk-plain");}}}},8000);try{{var h=+sessionStorage.getItem("sos_handoff");if(on&&!calm&&h&&Date.now()-h<12000&&/\\/road\\//.test(location.pathname)){{d.classList.add("arrive");setTimeout(function(){{d.classList.add("arrived");}},4500);}}}}catch(_){{}}}})();</script>
"""
WALK_HEAD = """<link rel="stylesheet" href="{base}walk/walk.css?v={v}">
""" + WALK_SWITCH

# the first thing a stranger reads. one plain line, then who we are.
WHAT_LINE = "two guys, 34 acres and a camera."
WHO_LINE = ("We're Chad and Daniel, a couple who bought 34 acres in Central New York with no idea what we were doing. "
            "We're building a homestead and filming all of it. Your support and our Etsy shop help turn our plans for the land into reality.")
US_PHOTO = "images/daniel_and_chad.webp"
US_ALT = "Chad and Daniel, side by side in front of a wooden fence"
MAKE_INTRO = "We make things. This is where we share them, and help you make your own. It'll grow as we build things for our 34 acres."

# the address people can write to, scrambled, so it isn't sitting in the page (or in this file) for the robots that collect addresses.
# js/site.js puts it back together when a person taps the button. to change it, run scramble("the new address") and paste the result.
def scramble(addr): return "".join(f"{ord(c) + 7 + i % 5:02x}" for i, c in enumerate(reversed(addr)))
HI = "74776c3877706976714b7a6c6a777a7569767f707578"

def hi_button(base, text="email us", solid=True):
    """the say hi button. with scripts off it goes to the say hi page, which says how else to reach us."""
    return f'<a class="btn{" solid" if solid else ""}" href="{base}say-hi/" data-hi="{HI}">{e(text)}</a>'

# ---------------- the stand: the wear stop on the walk, and our tent at the market on /road ----------------
# There is one list of what we sell: APPAREL and JEWELRY, up top. The wear page shows all of it. The stand and the tent show the four
# pieces of APPAREL (each hangs or sits at its "stand" spot in the 3D picture) and a board with the jewelry on it.
STAND_JEWELRY = "Earrings and bracelets Chad makes by hand, most of them one seed bead at a time. Every piece has its own listing on Etsy."

def stand_things(base):
    """everything on the stand, left to right: the four pieces of APPAREL, then the jewelry. shots = the photos you flip through on its card.
    out = its little picture leaves the site when scripts are off (Etsy, a new tab)."""
    things = [{"id": p.get("stand") or "piece-" + p["id"], "name": p["name"], "short": p["short"], "label": f"{p['kind']} · {p['price']}", "row": p.get("row", p["price"]),
               "blurb": p["blurb"], "fit": p["fit"], "img": p["img"], "alt": p["alt"], "href": listing(p["id"]), "out": True,
               "shots": [{"img": i, "alt": a} for i, a in [(p["img"], p["alt"]), *p.get("more", [])]]} for p in APPAREL]
    if JEWELRY:                     # one card for all of it: each photo is a piece, and the button goes to that piece's own listing
        j = JEWELRY[0]
        things.append({"id": "jewelry", "name": "handmade jewelry", "short": "jewelry", "label": "earrings + bracelets", "row": "by hand",
                       "blurb": STAND_JEWELRY, "fit": "", "img": j["img"], "alt": j["alt"], "href": base + "wear/#jewelry", "out": False,
                       "shots": [{"img": x["img"], "alt": x["alt"], "name": x["name"], "label": f"{x['kind']} · made by hand", "href": listing(x["id"])} for x in JEWELRY],
                       "more": ["all the jewelry", base + "wear/#jewelry"]})
    return things

def stand_tiles(base):
    """the things on the stand as a row of little pictures. with scripts on, each opens that thing's card (js/stand.js). with scripts off
    each is a plain link to where the card's button goes. it is also the way in for anyone who can't tap the things in the 3D picture."""
    return '<div class="wear-row stand-row">' + "".join(
        f'''<a href="{t['href']}" data-stand="{t['id']}"{' target="_blank" rel="noopener"' if t['out'] else ''} title="{e(t['name'])}">'''
        f'''{pic(base, t['img'], t['alt'], 84)}<span class="label wr-name">{e(t['short'])}</span><span class="label wr-price">{e(t['row'])}</span></a>''' for t in stand_things(base)) + "</div>"

def stand_card(base):
    """the card a thing on the stand opens, empty, and the list js/stand.js fills it from. once a page (the home page and /road)."""
    def shot(x):
        cw = crop_box(x["img"], (1, 1), (50, 50))[2]
        have = [w for w in (480, 720) if w < cw] + ([cw] if cw < 720 else [])       # a small original is offered at its own full size too
        copies = [f"{base}{variant(x['img'], w, (1, 1))} {w}w" for w in have]
        return {"src": copies[-1].split(" ")[0], "set": ", ".join(copies), **{k: x[k] for k in ("alt", "name", "label", "href") if k in x}}
    things = [{**{k: t[k] for k in ("id", "name", "label", "blurb", "fit", "href")}, "shots": [shot(x) for x in t["shots"]], "more": t.get("more")} for t in stand_things(base)]
    data = json.dumps(things).replace("</", "<" + chr(92) + "/")       # safe inside a script tag
    return f"""<dialog class="stand-card" id="stand-card" aria-labelledby="stand-name">
  <div class="stand-shots"><div class="stand-strip" id="stand-strip" tabindex="0" role="group" aria-label="photos"></div>
    <button type="button" class="stand-flip prev" id="stand-prev" aria-label="the photo before">&lsaquo;</button><button type="button" class="stand-flip next" id="stand-next" aria-label="the next photo">&rsaquo;</button>
    <p class="stand-count" id="stand-count" role="status"></p></div>
  <button type="button" class="stand-x">close</button>
  <div class="stand-in"><p class="label" id="stand-label"></p><h3 id="stand-name"></h3><p id="stand-blurb"></p><p class="fit" id="stand-fit"></p>
  <div class="btns"><a class="btn solid" id="stand-buy" target="_blank" rel="noopener">see it on etsy</a><a class="btn" id="stand-more" hidden></a></div></div>
</dialog>
<script type="application/json" id="stand-data">{data}</script>
<script src="{base}js/stand.js?v={ver("js/stand.js")}" defer></script>"""

def coffee_line():
    """buy us a coffee, the Same Old Samsara way (Chad, Nov 16: like the gas pump stop on /road, in this site's own look).
    in the walk there is a pot and two mugs on a stump by the fire (walk/mesh.js coffee()), and this line sits under that
    stop's buttons. one small line, no button, no ask beyond it. it is a tip jar: never say donation, charity or cause."""
    mug = ('<svg class="cup-i" viewBox="0 0 40 50" aria-hidden="true"><path class="st" d="M19.5 22c-3.4-3.6 3-6.2-.2-10.4a4.3 4.3 0 1 1-3.9 2.6"/>'
           '<path class="mug" d="M8 26h21v13a6 6 0 0 1-6 6h-9a6 6 0 0 1-6-6z"/><path d="M29 30h2.5a4 4 0 0 1 0 8H29"/><path d="M11.5 31.5v8"/></svg>')
    return f"""<p class="cup">{mug}<span>The fire runs on dead wood. We run on coffee. If the films are worth a cup to you, you can <a href="{COFFEE}" target="_blank" rel="noopener">buy us a coffee</a>.</span></p>"""

def walk_stops(base):
    """the stops, in the order you meet them. the ids are the 3D world's stop ids (walk/world.js STOP_IDS), so keep the two in step."""
    ep, first = EPISODES[0], EPISODES[-1]
    free = next(p for p in PATTERNS if p.get("featured"))
    ext = lambda t, u, solid=False: f'<a class="btn{" solid" if solid else ""}" href="{u}" target="_blank" rel="noopener">{e(t)}</a>'
    loc = lambda t, u, solid=False: f'<a class="btn{" solid" if solid else ""}" href="{base}{u}">{e(t)}</a>'
    return [
        {"id": "films", "name": "films", "light": "morning", "side": "left", "was": "films",
         "alt": f"A print of a bedsheet strung between two poles as a movie screen in a goldenrod meadow. A camera on a tripod faces the sheet and throws a picture on it, and a {BIRD} sits on one of the poles.",
         "body": f"""<p>{e(DOC_LINE)}</p>
      {yt_embed(ep, base, (330, 370))}
      <p class="label ep-line">newest · {e(ep_no(ep))} · {month_of(ep['date'])} · {e(ep['title'])}</p>""",
         "links": ext("start at episode 1", watch(first), True) + loc("all the films", "films/") + ext("subscribe", f"{YT}?sub_confirmation=1"),
         "after": inapp_tip()},
        {"id": "make", "name": "make", "light": "late morning", "side": "right", "was": "make patterns recipes",
         "alt": f"A print of a white camper in a meadow with its awning out, a table and two chairs under the awning, and a {BIRD} on the roof.",
         "body": f"<p>{e(MAKE_INTRO)}</p>",
         "links": loc("see what we make", "make/", True) + loc(f"free pattern: {free['name']}", f"patterns/{slug(free)}/") + loc("design your own", "bead-lab/")
                  + (loc("recipes", "recipes/") if len(RECIPES) >= 3 else "")},
        {"id": "wear", "name": "wear", "light": "noon", "side": "left", "was": "wear",
         "alt": f"A print of a small wooden stand beside an old apple tree, with a sign that says the stand. A crewneck, a hoodie and a tee hang on a rail, a beanie and a board of jewelry sit on the counter, and a {BIRD} sits up in the tree.",
         "body": f"""<p>Here's what we design and make, set out by the old apple tree. Tap something to see it up close.</p>
      {stand_tiles(base)}""",
         "links": loc("see it all", "wear/", True) + ext("our etsy shop", SHOP)},
        {"id": "land", "name": "the land", "light": "golden hour", "side": "left", "was": "land year",
         "alt": f"A print of a river at golden hour with tall hemlocks on both banks, rocks in the water, a {BIRD} on a rock, and geese flying over.",
         "body": "<p>34 acres in Central New York. Meadow, woods and a river, and a lot of figuring out. The plan is a homestead: a food forest, fruit trees, a garden and a lot of plants.</p>",
         "links": loc("about the land", "land/", True) + loc("the land, month by month", "land/#year")},
        {"id": "field-guide", "name": "the field guide", "light": "sunset", "side": "right",
         "alt": f"A print of the woods at sunset: a mossy log with mushrooms on it, a {BIRD} on the log, and a raccoon looking around a tree trunk at a trail camera.",
         "body": "<p>Who lives here, and what we've found so far. We're not experts, so it's part guessing game. The trail cam got a raccoon on its first night.</p>",
         "links": loc("open the field guide", "land/#critters", True)},
        {"id": "follow", "name": "follow along", "light": "dusk", "side": "right", "was": "follow", "rail": False,      # a stop on the walk, but not in the list of stops (Chad, Nov 12)
         "alt": f"A print of a campfire at nightfall with two camp chairs pulled up to it, a {BIRD} on the back of one, a coffee pot and two mugs on a stump by the fire, and a camper with its windows lit in the distance.",
         "body": "<p>Pull up a chair. New films go up on YouTube first. The small stuff in between goes everywhere else.</p>",
         "links": ext("youtube", YT, True) + ext("instagram", IG) + ext("tiktok", TT) + ext("pinterest", PIN),
         "after": coffee_line()},
        {"id": "say-hi", "name": "say hi", "light": "night", "side": "left",
         "alt": f"A print of a mailbox at night with a little lantern hanging on its post, a {BIRD} sitting on the mailbox, and the moon over the trees.",
         "body": f"""<div class="us">{pic(base, US_PHOTO, US_ALT, 96)}<p>That's us. Write to us, we read everything. Or sign up for the newsletter and we'll write when there's something worth saying.</p></div>""",
         "links": hi_button(base) + ext("message us on instagram", IG) + ext("the newsletter", NEWSLETTER) + loc("who we are", "about/")},
        {"id": "road", "name": "the road", "light": "first light", "side": "left",
         "alt": f"A print of a country road at first light, seen from the middle of it. It runs east past a goldenrod meadow toward the sunrise, and a {BIRD} flies off ahead.",
         "body": "<p>When the cold comes we hitch up and head south. Winters we travel as Pneuma Nomads, and the road has a page of its own.</p>",
         "links": loc("keep going down the road", "road/", True) + ext("pneuma nomads on youtube", PN_YT) + ext("instagram", PN_IG) + ext("tiktok", PN_TT) + ext(PN_SPOTIFY_TEXT, PN_SPOTIFY)},
    ]

def gate_buttons(base, variant):
    """the two buttons on the first screen. someone new should start at episode 1, so that's the main one.
    people who came from Pinterest came for the jewelry and the patterns, so they get those instead (the head script sets data-from)."""
    ep, first = EPISODES[0], EPISODES[-1]
    films = f"""<div class="btns hero-btns for-all"><a class="btn solid" href="{watch(first)}" target="_blank" rel="noopener">start at episode 1</a>
        <a class="btn" href="#stop-films" data-walk-play="{ep['id']}">watch the newest episode</a></div>"""
    pins = f"""<div class="btns hero-btns for-pin"><a class="btn solid" href="{base}wear/#jewelry">the jewelry</a>
        <a class="btn" href="{base}patterns/#free">free patterns</a></div>"""
    return pins.replace(" for-pin", "") if variant == "pin" else films + pins if variant == "home" else films.replace(" for-all", "")

def walk_block(base, variant="home"):
    kicker = {"ig": "everything from the bio", "yt": "thanks for watching", "pin": "handmade jewelry + beading patterns"}.get(variant, "")
    ep = EPISODES[0]
    stops = walk_stops(base)
    still = lambda n, sid, alt, lazy=True: pic(base, f"images/walk/{n}-{sid}.webp", alt, (330, 620), cls="still", lazy=lazy)
    trail = "".join(f'<li><a href="#stop-{st["id"]}" data-go="{i}"><i aria-hidden="true"></i><span>{e(st["name"])}</span></a></li>' for i, st in enumerate(stops, 1) if st.get("rail", True))
    # the old home page had #films, #make, #patterns, #recipes, #wear, #land, #year and #follow. those addresses still land on the stop that has that thing now.
    was = lambda st: "".join(f'<span class="was" id="{w}"></span>' for w in st.get("was", "").split())
    cards = "".join(f"""
  <article class="stop {st['side']}" id="stop-{st['id']}" data-stop="{i}">
    {still(i, st['id'], st['alt'])}
    <div class="card">{was(st)}
      <p class="label where"><span>stop {i} of {len(stops)}</span><span class="light">{e(st['light'])}</span></p>
      <h2>{e(st['name'])}</h2>
      {st['body']}
      <div class="btns">{st['links']}</div>{st.get('after', '')}
    </div>
  </article>""" for i, st in enumerate(stops, 1))
    return f"""<section class="walk" id="walk" aria-label="a walk around the land" data-bird="{BIRD}" data-film="{base}{variant_for_film(ep['img'])}" data-art="{base}walk/stand-art.webp?v={ver('walk/stand-art.webp')}">
<nav class="trail" aria-label="stops on the walk"><div class="trail-in">
  <ol id="trail-list">
    <li><a href="#walk" data-go="0"><i aria-hidden="true"></i><span>the gate</span></a></li>
    {trail}
  </ol>
</div></nav>
<div class="walk-view">
  <canvas class="walk-gl" aria-hidden="true"></canvas>
  <div class="walk-hot"></div>
  <p class="walk-say label" role="status"></p>
  <button class="walk-sound" type="button" aria-pressed="false" hidden><span>sound: off</span></button>
</div>
<div class="walk-stops">
  <header class="stop gate" id="stop-gate" data-stop="0">
    {still(0, "gate", f"A print of an open gate at sunrise. A {BIRD} sits on the gate post, goldenrod grows on both sides of the track, and a camper is parked far off in the meadow.", lazy=False)}
    <div class="gate-text">
      {f'<p class="label kicker">{e(kicker)}</p>' if kicker else ''}
      <p class="label now" data-now="{base}road/" hidden><i aria-hidden="true"></i><span data-now-text></span></p>
      <h1>same old samsara.</h1>
      <p class="tag">the same old cycle.</p>
      <p class="what">{e(WHAT_LINE)}</p>
      <p class="def">{e(WHO_LINE)}</p>
      {gate_buttons(base, variant)}
    </div>
    <p class="label walk-hint"><span class="on">scroll to walk the land</span><span class="off">the land, stop by stop</span> <a href="#stop-end"><span class="on">skip the walk</span><span class="off">skip to the end</span></a>
      <span class="try">this is the still version, because your device asks for less motion. <a href="?walk">show the moving one</a></span></p>
  </header>{cards}
  <div class="stop end" id="stop-end">
    <div class="end-text">
      <p class="tag">the same old cycle.</p>
      <p class="def">That's the walk. The road goes on from here.</p>
      <div class="btns center"><a class="btn solid" href="#walk" data-again>walk it again</a><a class="btn" href="{base}road/">keep going down the road</a><a class="btn" href="{base}land/">more from the land</a></div>
    </div>
  </div>
</div>
</section>"""

def variant_for_film(rel):
    """the newest episode's picture, as the walk paints it on the bedsheet screen: 480 wide is plenty for that"""
    return variant(rel, 480)

def make_shelves(base):
    """everything we make, one shelf per kind, on the make page. list order is page order.
    a new kind (how-to guides, say) is one more dict here, once it has a page to link to."""
    free = [p for p in PATTERNS if p.get("featured")]
    picks = [p for p in PATTERNS if p.get("design") and not p.get("featured") and not p.get("hold")][:3]
    return [
        {"id": "patterns", "name": "beading patterns", "count": f"{len(PATTERNS)} patterns", "feature": True,
         "note": "Brick stitch and bead loom patterns with every bead charted, a word chart you can tick off and the Toho colors listed. All of them are free.",
         "items": patterns_grid(base, free + picks, show_filters=False),
         "links": [(f"every pattern ({len(PATTERNS)})", "patterns/"), ("design your own", "bead-lab/")]},
        {"id": "recipes", "name": "recipes", "count": f"{len(RECIPES)} so far",
         "note": "Nothing fancy, mostly made by feel.",
         "items": f"""<div class="rcards">{"".join(recipe_card(r, f"{base}recipes/{r['slug']}/") for r in RECIPES)}</div>""",
         "links": [("all recipes", "recipes/")] if len(RECIPES) > 1 else []},
    ]

def make_block(base):
    out = ""
    for sh in make_shelves(base):
        btns = "".join(f"""<a class="btn{' solid' if i == 0 else ''}" href="{base}{href}">{e(t)}</a>""" for i, (t, href) in enumerate(sh["links"]))
        out += f"""<div class="shelf{' big' if sh.get("feature") else ''}" id="{sh['id']}"><div class="shelf-head reveal"><h2>{e(sh['name'])}</h2><span class="label">{e(sh["count"])}</span></div><p class="lede reveal">{e(sh['note'])}</p>
  {sh['items']}
  {f'<div class="btns reveal">{btns}</div>' if btns else ''}</div>"""
    return out

def make_page():
    base = "../"
    jump = " · ".join(f"""<a href="#{sh['id']}">{e(sh['name'])}</a>""" for sh in make_shelves(base))
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <h1>make</h1><p class="tag">what we make, and how.</p>
  <p class="def">{e(MAKE_INTRO)}</p>
  <p class="label shelf-jump">{jump}</p>
</div></section>
<section class="section"><div class="wrap">{make_block(base)}</div></section>"""
    return page("Make: Beading Patterns + Recipes | Same Old Samsara",
                "Everything we make and how we made it: brick stitch and bead loom beading patterns, recipes, and more as we go.",
                base, "make/", body, here="make/")

def home(variant="home"):
    """the walk, and then the footer. that's the whole page (Chad, Nov 12): the walk ends on its last card, and the footer is the bottom.
    what used to come after the walk lives on its own page now: every episode on /films, the photos, today on the land and the wheel
    of the year on /land. (the make, jewelry and follow sections before that are stops on the walk, and pages in the menu.)"""
    base = "" if variant == "home" else "../"
    body = walk_block(base, variant) + stand_card(base)
    path = "" if variant == "home" else f"{variant}/"
    return page("Same Old Samsara | Films From the Land, Handmade Jewelry, Beading Patterns",
                "Same Old Samsara: a documentary about building a homestead on 34 acres in Central New York, handmade beaded jewelry, and brick stitch and bead loom patterns.",
                base, path, body, noindex=variant != "home", jsonld=[ORG, {"@context": "https://schema.org", "@type": "WebSite", "name": "Same Old Samsara", "url": SITE + "/"}] if variant == "home" else None,
                image=f"{SITE}/images/og-walk.jpg" if (ROOT / "images/og-walk.jpg").exists() else None,
                extra_head=WALK_HEAD.format(base=base, v=ver("walk/walk.css")), body_class="has-walk",
                extra_js=f'<script type="module" src="{base}walk/walk.js?v={ver("walk/walk.js")}"></script>')

def fieldguide_block(base):
    """the field guide, as a part of the land page. every card keeps the id it always had: the pins link to them."""
    kind = {i: k for k, ids in FG_KIND.items() for i in ids}
    assert set(kind) == {f["id"] for f in FINDS} and sum(len(v) for v in FG_KIND.values()) == len(FINDS), "every find needs one kind in FG_KIND"
    def critter(c):
        clip = f' data-clip="{base}{c["clip"]}"' if c.get("clip") else ""
        return f"""<button class="critter reveal" type="button" id="{c['id']}" data-id="{c['id']}"{clip} aria-label="who's this? tap to see">
  <span class="cframe">{pic(base, c['img'], c['name'], (260, 390), shape=(1, 1), style=f"transform-origin:{c['focus']};--zoom:{c.get('zoom', 4.5)}")}</span>
  <span class="label q">who's this?</span><span class="ans"><strong>{e(c['name'])}</strong><span>{e(c['note'])}</span></span></button>"""
    crit = "".join(critter(c) for c in CRITTERS)
    finds = "".join(f"""<button class="find reveal" type="button" id="{f['id']}" data-id="{f['id']}" data-kind="{kind[f['id']]}" aria-label="turn over: {e(f['hint'])}">
  <span class="face back"><span class="label">find no. {i:02d}</span><span class="hint">{e(f['hint'])}</span><span class="label tap">tap to turn over</span></span>
  <span class="face front">{pic(base, f['img'], f['name'], (170, 260), shape=(4, 3), hold=True)}<strong>{e(f['name'])}</strong><span>{e(f['note'])}</span></span></button>""" for i, f in enumerate(FINDS, 1))
    chips = "".join(f'<button type="button" data-kind="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(t)}</button>' for k, t in FG_CHIPS)
    # someone who taps a pin lands on one card, half way down this page, knowing nothing about us. js/fieldguide.js puts this under that card.
    hello = f"""<aside class="fg-hello" id="fg-hello" hidden>
  {pic(base, US_PHOTO, US_ALT, 64)}
  <div><p>This is from our 34 acres in Central New York. We're Chad and Daniel, and we're filming all of it.</p>
  <div class="btns"><a class="btn solid" href="{base}films/">watch the films</a><a class="btn" href="{base}wear/#jewelry">see the jewelry</a><a class="btn" href="{base}about/">who we are</a></div></div>
</aside>"""
    return f"""<section class="section" id="field-guide"><div class="wrap">{section_head("the field guide", "who lives here, and what we've found")}
  <p class="lede reveal">Everything here was found on our land. We're not experts. We're learning it one walk at a time, and this guide grows as we do.</p>
  <div class="chips fg-chips reveal" id="fg-chips" role="group" aria-label="what to show">{chips}</div>
  <div class="fg-group" data-group="critters"><h3 class="fg-h reveal">who lives here <span class="label">they start zoomed way in. guess, then tap</span></h3>
  <div class="critters" id="critters">{crit}</div>
  <p class="label tally" id="met"></p></div>
  <div class="fg-group" data-group="finds"><h3 class="fg-h reveal">things to find <span class="label">read the hint, then turn it over</span></h3>
  <div class="finds" id="finds">{finds}</div>
  <p class="label tally" id="found"></p></div>
  <div class="btns reveal"><button type="button" class="btn" id="resetfg">start over</button><a class="btn solid" href="{base}films/">watch the films</a></div>
</div></section>
{hello}"""

def land_page():
    """the land and the field guide, one page (Nov 13). the map is how you browse by place, the wheel is how you browse by
    season, and both point into the same cards. every old field-guide/#id address still lands on its card: fieldguide_moved()."""
    base = "../"
    strip = "".join(f'<figure class="field reveal">{pic(base, src, cap, 330)}<figcaption><span class="label">field note</span> {e(cap)}</figcaption></figure>' for src, cap, _ in PHOTOS)
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <h1>the land</h1><p class="tag">34 acres. central new york.</p>
  <p class="def">We bought it in September 2026: meadow, woods and a river, with one rough track in. No house yet, no barn, no tractor. Slowly we're building it into a homestead, with a food forest, fruit trees and a garden, and the films are the record of figuring it out.</p>
  <nav class="jump" aria-label="on this page"><a href="#map">the map</a><a href="#year">the year</a><a href="#field-guide">the field guide</a><a href="#photos">photos</a></nav>
</div><div class="wrap">{almanac_strip()}</div></section>
<section class="section" id="map"><div class="wrap">{section_head("the map", "tap a spot")}{map_block(base)}</div></section>
<section class="section band soft" id="year"><div class="wrap">{section_head("the wheel of the year", "what the land is doing, month by month")}{wheel_block()}</div></section>
{fieldguide_block(base)}
<section class="section band soft" id="photos"><div class="wrap">{section_head("photos from the land", "field notes")}<div class="fieldgrid">{strip}</div>
<div class="btns reveal"><a class="btn solid" href="{base}films/">watch the films</a><a class="btn" href="{base}about/">who we are</a></div></div></section>"""
    return page("The Land + Field Guide | 34 Acres in Central New York | Same Old Samsara",
                "34 acres of meadow, woods and river in Central New York that we're slowly building into a homestead. A map, the wheel of the year, and a field guide to the animals, plants and mushrooms we've found.",
                base, "land/", body, here="land/", image=f"{SITE}/images/land/mist-sunrise.jpg",
                extra_js=f'<script src="{base}js/fieldguide.js?v={ver("js/fieldguide.js")}" defer></script>')

def films_page():
    base = "../"
    ld = [{"@context": "https://schema.org", "@type": "VideoObject", "name": f'{x["title"]} ({x["label"]})', "description": x["blurb"],
           "thumbnailUrl": f'{SITE}/{x["img"]}', "uploadDate": x["date"],
           "embedUrl": f'https://www.youtube-nocookie.com/embed/{x["id"]}', "url": watch(x)} for x in EPISODES]
    first_line, rest = DOC_LINE.split(". ", 1)
    n = len(EPISODES)
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <h1>films</h1><p class="tag">{e(first_line.lower())}.</p>
  <p class="def">{e(rest)} We're Chad and Daniel, a couple with no homesteading background and one camera.</p>
  <p class="label status">season 1 · {n} episodes · season 2 starts in 2027</p>
</div></section>
<section class="section"><div class="wrap">{section_head("season 1", "2026")}{film_main(base, lazy=False)}
  <p class="lede reveal films-lede">New here? Start at episode 1. It's one story, told in order.</p>
  {episode_list(base, EPISODES[1:], blurbs=True)}
</div></section>
<section class="section band soft"><div class="wrap">{section_head("between episodes", "shorts + the rest")}{follow_block()}</div></section>"""
    return page("Films | A Documentary From Our Land | Same Old Samsara",
                "Same Old Samsara is a documentary series about our first year building a homestead on 34 acres in Central New York. Season 1, 2026.",
                base, "films/", body, here="films/", jsonld=ld, image=f"{SITE}/{EPISODES[0]['img']}")

def pattern_order():
    """the featured free one, the other free ones (one we're holding back goes last of those), then the paid ones"""
    shown = [p for p in PATTERNS if has_page(p)]
    return sorted(shown, key=lambda p: (not p.get("featured"), not p.get("free"), bool(p.get("hold")), "halloween" in p["cats"], not p.get("design"), p["name"]))

def patterns_page():
    base = "../"
    order = pattern_order()
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": "Same Old Samsara beading patterns",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"], "url": f"{SITE}/patterns/{slug(p)}/"} for i, p in enumerate(order)]}]
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <p class="label kicker"><a href="{base}make/">make</a> · patterns</p><h1>beading patterns</h1><p class="tag">every one of them free.</p>
  <p class="def">Brick stitch and bead loom patterns by Same Old Samsara. Every PDF has the bead diagram, a word chart you can tick off row by row, and the colors. They used to sell on Etsy. Now they're free here, you just leave your email and we'll write when there's a new one.</p>
  <div class="btns center"><a class="btn" href="{base}bead-lab/">design your own</a><a class="btn" href="{COFFEE}" target="_blank" rel="noopener">tip us a coffee</a></div>
</div></section>
<section class="section"><div class="wrap">{patterns_grid(base, order)}
  <div class="note reveal"><p><strong>Don't bead?</strong> See <a href="{base}wear/">the finished pieces</a>.</p></div>
</div></section>"""
    return page("Beading Patterns: Brick Stitch + Bead Loom PDFs | Same Old Samsara",
                "Brick stitch and bead loom beading patterns: rainbow parrot, squid and jellyfish wavy fringe, silly goose, triceratops, om, flying saucer and more. Every PDF is a free download.",
                base, "patterns/", body, here="make/", jsonld=ld, image=f"{SITE}/{pattern_img(next(p for p in order if p.get('design') and not p.get('hold')))}")

def pdf_size(f):
    """ '0.7 MB', so nobody on phone data is surprised by the download """
    return f'{(ROOT / "assets" / (f + ".pdf")).stat().st_size / 1e6:.1f} MB'

def pattern_gate(base, p):
    """leave an email, get the pdf. it's a static site, so this is an honor system: the pdfs sit in assets/ like always.
    with scripts off the plain links show. once someone signs up, this browser remembers and skips the form next time."""
    files = pdfs(p)
    links = "".join(f'<a class="btn{" solid big" if i == 0 else ""}" href="{base}assets/{f}.pdf" target="_blank" rel="noopener" download>'
                    f'{"download the pdf" if len(files) == 1 else "download: " + e(lbl)}</a>' for i, (lbl, f) in enumerate(files))
    sizes = ", ".join(pdf_size(f) for _, f in files)
    tip = (f'<p class="pgate-tip">Free, always. If it saved you a few bucks, pay what you want with a '
           f'<a href="{COFFEE}" target="_blank" rel="noopener">coffee for us</a>. Totally optional.</p>')
    cfg = e(json.dumps({"kit": KIT_FORM, "gform": GFORM_POST, "f": GFORM_FIELDS}))
    return f"""<div class="pgate" data-cfg="{cfg}">
        <form class="pgate-form" novalidate>
          <label class="label" for="pg-email">leave your email, get the pdf</label>
          <div class="pgate-row"><input id="pg-email" type="email" name="email" required autocomplete="email" inputmode="email" placeholder="your email">
          <button class="btn solid" type="submit">get the free pdf</button></div>
          <p class="pgate-err label" role="alert" hidden>that email doesn't look right. try again?</p>
          <p class="label dl-help">we'll write when there's a new pattern. no spam, unsubscribe anytime.</p>
        </form>
        <div class="pgate-files" hidden>
          <p class="pgate-thanks">You're in. Here it is.</p>
          <div class="btns">{links}</div>
          <p class="label dl-help">{"a pdf" if len(files) == 1 else f"{len(files)} pdfs"}, {sizes}. if it doesn't save, open this page in your own browser first.</p>
          {tip}
        </div>
        <noscript><div class="btns">{links}</div>{tip}</noscript>
      </div>"""

def pattern_detail(p):
    base = "../../"
    url = f"{SITE}/patterns/{slug(p)}/"
    img_abs = f"{SITE}/{pattern_img(p)}"
    title_name = p["name"].replace(" (wavy fringe)", "").replace(" (3 sizes)", "")
    kind = "Bead Loom" if p["type"] == "loom" else "Brick Stitch"
    free = True
    product = {"@context": "https://schema.org", "@type": "Product",
               "name": f"{title_name.title()} {kind} Beading Pattern (PDF)",
               "description": p["blurb"], "image": [img_abs], "sku": f'SD-{p.get("etsy") or p["file"]}',
               "brand": {"@type": "Brand", "name": "Same Old Samsara"}, "category": "Arts & Crafts > Beading Patterns",
               "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "availability": "https://schema.org/InStock",
                          "url": url, "seller": {"@type": "Organization", "name": "Same Old Samsara"}}}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "patterns", "item": SITE + "/patterns/"},
        {"@type": "ListItem", "position": 3, "name": p["name"], "item": url}]}
    rows = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in facts(p))
    d = None if p.get("old_pdf") else design(p)
    swatches = ""
    if d:
        swatches = "".join(f'<li><i style="background:{c["hex"]}"></i>{e(c["name"])}</li>' for c in d["colorways"][0]["colors"].values())
        swatches = f'<h3 class="mini">the colors</h3><ul class="swatches">{swatches}</ul>'
    inside = ["Bead diagram, every bead drawn", "Word chart with a checkbox for every row", "Color legend with Toho codes + how many beads to buy",
              "Stitch guide with thread paths", "Step by step how-to"] if d else ["Bead diagram", "Word chart", "Color legend"]
    if d and d.get("wave"): inside.insert(0, "The wave: how the wavy fringe works")
    related = [q for q in PATTERNS if q is not p and not q.get("hold") and set(q["cats"]) & set(p["cats"])][:3]
    related = related or [q for q in PATTERNS if q is not p and q.get("design") and not q.get("hold")][:3]
    rel = patterns_grid(base, related, show_filters=False) if related else ""
    get = pattern_gate(base, p)
    body = f"""<section class="section pdetail"><div class="wrap">
  <p class="label crumbs"><a href="{base}patterns/">patterns</a> / {e(p['type'])}</p>
  <div class="pd">
    <div class="pd-img">{pic(base, pattern_img(p), f"{p['name']} {p['type']} beading pattern" + (", every bead charted" if d else ""), (358, 620), lazy=False)}</div>
    <div class="pd-info">
      <h1>{e(title_name)}</h1><p class="label">{e(p['type'])} beading pattern · pdf</p>
      <p class="pd-blurb">{e(p['blurb'])}</p>
      {get}
      <table class="facts">{rows}</table>
      {swatches}
      <h3 class="mini">what's inside</h3><ul class="inside">{''.join(f'<li>{e(x)}</li>' for x in inside)}</ul>
      <p class="label">free to download and stitch. it works as earrings, a pendant, a keychain, a pin or a sew-on patch. you can sell what you make from it.</p>
    </div>
  </div>
  {f'<div class="related">{section_head("you might also like")}{rel}</div>' if rel else ''}
</div></section>"""
    desc = f"{title_name.title()} {kind.lower()} beading pattern PDF by Same Old Samsara. {p['blurb']} Free download."
    return page(f"Free {title_name.title()} {kind} Pattern (PDF) | Same Old Samsara", desc, base, f"patterns/{slug(p)}/", body,
                here="make/", jsonld=[product, crumbs], image=img_abs,
                extra_js=f'<script src="{base}js/patterns.js?v={ver("js/patterns.js")}" defer></script>')

def beadlab_page():
    base = "../"
    pal = json.dumps([{"n": n, "c": c} for n, c in TOHO])
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <p class="label kicker"><a href="{base}make/">make</a> · design your own</p><h1>the bead lab</h1><p class="tag">design your own brick stitch pattern.</p>
  <p class="def">Tap beads to color them. Mirror mode keeps it symmetric. When you like it, grab the word chart and stitch it for real. It saves in your browser, so you can come back to it.</p>
</div></section>
<section class="section lab-section"><div class="wrap">
  <div class="lab" id="lab" data-palette='{e(pal)}'>
    <div class="lab-tools">
      <div class="palette" id="palette" role="radiogroup" aria-label="bead colors"></div>
      <div class="tool-row">
        <button type="button" data-tool="paint" aria-pressed="true">paint</button>
        <button type="button" data-tool="erase" aria-pressed="false">erase</button>
        <button type="button" data-tool="fill" aria-pressed="false">fill</button>
        <button type="button" id="mirror" aria-pressed="true">mirror</button>
      </div>
      <div class="tool-row">
        <button type="button" id="undo">undo</button><button type="button" id="clear">clear</button>
        <label class="size">size <select id="labsize"><option value="14x18">small</option><option value="18x26" selected>medium</option><option value="24x34">large</option></select></label>
      </div>
      <div class="tool-row">
        <button type="button" class="solid" id="chartbtn">word chart</button><button type="button" id="png">save image</button>
      </div>
      <p class="label" id="labcount">0 beads</p>
      <p class="label touch-tip">one finger paints. pinch with two to zoom in.</p>
    </div>
    <div class="lab-board"><svg id="board" role="img" aria-label="brick stitch grid. tap or drag across the beads to color them."></svg></div>
  </div>
  <div class="chart-out" id="chartout" hidden><h3 class="mini">your word chart</h3><p class="label">rows top to bottom. → left to right, ← right to left. start with a ladder of your widest row.</p><pre id="charttext"></pre>
    <button type="button" class="btn" id="copychart">copy it</button></div>
  <div class="note reveal"><p>Made something? Tag <strong>@sameoldsamsara</strong>. Want a finished pattern instead? <a href="{base}patterns/">The pattern library</a>.</p></div>
</div></section>"""
    return page("The Bead Lab: Design Your Own Brick Stitch Pattern | Same Old Samsara",
                "A free brick stitch pattern maker. Color beads on a real offset brick grid with Toho colors, mirror for symmetry, and get a word chart to stitch from.",
                base, "bead-lab/", body, here="bead-lab/", extra_js=f'<script src="{base}js/beadlab.js" defer></script>')

def fieldguide_moved():
    """the field guide moved onto the land page (Nov 13). every nature pin on Pinterest links to field-guide/#<id>, so this page
    sends people to land/ with the same #id, and js/fieldguide.js opens that card there. no #id: the top of the guide.
    with scripts off the #id can't be passed on, so it goes to the top of the guide."""
    title, desc = "The Field Guide: Who Lives on the Land | Same Old Samsara", "A little field guide to our 34 acres in Central New York: the animals, plants and mushrooms we've found so far."
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{e(title)}</title>
<script>location.replace("../land/" + (location.hash.length > 1 ? location.hash : "#field-guide"));</script>
<noscript><meta http-equiv="refresh" content="0; url=../land/#field-guide"></noscript>
<link rel="canonical" href="{SITE}/land/"><meta name="robots" content="noindex, follow"><meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}/images/land/grasshopper.jpg"><meta property="og:url" content="{SITE}/land/"><meta property="og:type" content="website">
<link rel="icon" type="image/svg+xml" href="../favicon/favicon.svg"></head>
<body><p>the field guide is on the land page now: <a href="../land/#field-guide">sameoldsamsara.xyz/land</a></p></body></html>
"""

def wear_page():
    """the wear stop's page: the apparel we designed first (photo, price, what it is, how it fits), then the jewelry Chad makes.
    every card opens its own Etsy listing in a new tab. the whole card is one link, so the button in it is a span, not a second link."""
    base = "../"
    apparel = "".join(f"""<a class="acard reveal" href="{listing(p['id'])}" target="_blank" rel="noopener">
      {pic(base, p['img'], p['alt'], (350, 250))}
      <div class="acard-text"><span class="label">{e(p['kind'])} · {e(p['price'])}</span><h3>{e(p['name'])}</h3>
        <p>{e(p['blurb'])}</p><p class="fit">{e(p['fit'])}</p><span class="btn solid">see it on etsy</span></div></a>""" for p in APPAREL)
    cards = "".join(f"""<a class="wcard reveal" href="{listing(p['id'])}" target="_blank" rel="noopener">
      {pic(base, p['img'], p['alt'], (170, 260))}<div><h3>{e(p['name'])}</h3><span class="label">{e(p['kind'])}</span></div></a>""" for p in JEWELRY)
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Apparel and handmade jewelry by Same Old Samsara", "url": SITE + "/wear/",
           "isPartOf": {"@type": "WebSite", "name": "Same Old Samsara", "url": SITE + "/"},
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"], "url": listing(p["id"])} for i, p in enumerate(APPAREL + JEWELRY)]}}]
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <h1>wear</h1><p class="tag">things we designed. jewelry made by hand.</p>
  <p class="def">A few things we designed and wear ourselves, made to order, and the earrings and bracelets Chad makes by hand. All of it is sold through our Etsy shop, where the sizes and the checkout are.</p>
  <div class="btns center"><a class="btn solid" href="{SHOP}" target="_blank" rel="noopener">our etsy shop</a><a class="btn" href="{DEPOP}" target="_blank" rel="noopener">also on depop</a></div>
  {inapp_tip()}
</div></section>
<section class="section" id="apparel"><div class="wrap">{section_head("things we designed", "made to order. tap one to see it on etsy")}
  <div class="agrid">{apparel}</div>
</div></section>
<section class="section" id="jewelry"><div class="wrap">{section_head("jewelry", "made by hand. tap one to see it on etsy")}
  <div class="wgrid">{cards}</div>
  <div class="note reveal"><p><strong>Rather make your own?</strong> The <a href="{base}patterns/">beading patterns</a> are here too, and every one is free.</p></div>
</div></section>"""
    return page("Wear: Apparel + Handmade Jewelry | Same Old Samsara",
                "A mushroom collage crewneck, a crow hoodie, a tee and a beanie we designed, plus beaded earrings and bracelets Chad makes by hand. All sold through our Etsy shop.",
                base, "wear/", body, here="wear/", jsonld=ld, image=f"{SITE}/{APPAREL[0]['img']}")

def say_hi_page():
    """the mailbox stop's page: write to us, or sign up for the newsletter."""
    base = "../"
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <div class="us-big">{pic(base, US_PHOTO, US_ALT, 220, lazy=False)}</div>
  <h1>say hi</h1><p class="tag">we read everything.</p>
</div></section>
<section class="section"><div class="wrap prose reveal">
  <p>Write to us about the land, the films, a pattern that won't behave, or anything else. A message on <a href="{IG}" target="_blank" rel="noopener">Instagram</a> works too.</p>
  <div class="btns">{hi_button(base)}<a class="btn" href="{IG}" target="_blank" rel="noopener">message us on instagram</a></div>
  <h2>the newsletter</h2>
  <p>Sign up and we'll write when there's something worth saying.</p>
  <div class="btns"><a class="btn solid" href="{NEWSLETTER}" target="_blank" rel="noopener">sign up for the newsletter</a><a class="btn" href="{base}about/">who we are</a></div>
</div></section>"""
    return page("Say Hi | Same Old Samsara", "Write to Chad and Daniel of Same Old Samsara, or sign up for the newsletter.",
                base, "say-hi/", body, here="say-hi/")

def moved(title, to, canonical):
    """a tiny page for an address people guess (/shop, /contact). it sends them on, and tells search engines where the real page is."""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{e(title)} | Same Old Samsara</title>
<link rel="canonical" href="{SITE}/{canonical}"><meta name="robots" content="noindex, follow"><link rel="icon" type="image/svg+xml" href="../favicon/favicon.svg"><meta http-equiv="refresh" content="0; url={to}"></head>
<body><p>this way: <a href="{to}">sameoldsamsara.xyz/{canonical}</a></p></body></html>
"""

def go_page():
    """sameoldsamsara.xyz/go, the QR code's address. it sends people on to GO_TO three ways (script, meta refresh, a link to tap),
    and the home page is always there as the way back if the place it points at is ever down."""
    to = GO_TO.strip() or SITE + "/"
    assert to.startswith("https://"), "GO_TO must be a full https:// address"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>this way | Same Old Samsara</title>
<meta name="robots" content="noindex, nofollow"><meta name="referrer" content="no-referrer-when-downgrade"><link rel="icon" type="image/svg+xml" href="../favicon/favicon.svg">
<meta http-equiv="refresh" content="1; url={e(to)}"><script>location.replace({json.dumps(to)});</script>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#fff4d9;color:#514f4c;font:18px/1.6 Georgia,serif;text-align:center}}a{{color:#514f4c}}p{{margin:.4em 1em}}</style></head>
<body><main><p>this way: <a href="{e(to)}">{e(to.removeprefix("https://").rstrip("/"))}</a></p><p><small>not loading? the home page is <a href="{SITE}/">sameoldsamsara.xyz</a>.</small></p></main></body></html>
"""

def about_page():
    base = "../"
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <div class="us-big">{pic(base, US_PHOTO, US_ALT, 220, lazy=False)}</div>
  <h1>who's behind this</h1><p class="tag">chad + daniel.</p>
</div></section>
<section class="section"><div class="wrap prose reveal">
  <p>We're Chad and Daniel, a couple who'd never homesteaded a day in our lives. In September 2026 we bought 34 acres in Central New York: meadow, woods and a river. We're building a homestead there, one tree at a time, with a food forest, a garden and more plants than we can name. We joke that it's our compound. And we're filming all of it. Summers on the land, winters on the road in our RV as <a href="{PN}">Pneuma Nomads</a>.</p>
  <p><strong>Same Old Samsara</strong> is Chad's creative outlet. It started with memes, then beads and patterns, and now it's mostly film. Later maybe screen prints, or things made from what grows on the land.</p>
  <p>Samsara is the wheel: birth, death, coming back around. The {BIRD} sits on the ouroboros, the snake eating its tail. Seasons come back. Projects get set down and picked back up. The same old cycle.</p>
  <h2>what's here</h2>
  <ul>
    <li><a href="{base}films/">Films</a>: the documentary, a season a year on <a href="{YT}" target="_blank" rel="noopener">YouTube</a>.</li>
    <li><a href="{base}wear/">Wear</a>: a crewneck, a hoodie, a tee and a beanie we designed, and beaded earrings and bracelets made by hand. All sold through our Etsy shop.</li>
    <li><a href="{base}patterns/">Beading patterns</a>: brick stitch and bead loom PDFs. Every one is a free download.</li>
    <li><a href="{base}bead-lab/">The bead lab</a>: a free tool to design your own brick stitch pattern.</li>
    <li><a href="{base}land/#field-guide">The field guide</a>: the animals, plants and mushrooms we've found on the land so far.</li>
  </ul>
  <h2 id="say-hi">say hi</h2>
  <p>Write to us, we read everything. A message on <a href="{IG}" target="_blank" rel="noopener">Instagram</a> or <a href="{SHOP}" target="_blank" rel="noopener">Etsy</a> works too.</p>
  <div class="btns">{hi_button(base)}<a class="btn" href="{IG}" target="_blank" rel="noopener">message us on instagram</a><a class="btn" href="{NEWSLETTER}" target="_blank" rel="noopener">the newsletter</a></div>
</div></section>"""
    return page("About | Same Old Samsara", "Same Old Samsara is the creative outlet of Chad and Daniel: films from their land in Central New York, handmade beaded jewelry and beading patterns.",
                base, "about/", body, here="about/", jsonld=[ORG])

PN_MARK = ('<svg viewBox="0 99 375 198" aria-hidden="true"><g fill="currentColor" transform="translate(1,99)">'
           '<path transform="translate(7.66,197.47)" d="M0-23.83V-190.67H143v23.83h23.84v71.5H143V-71.5H47.67v47.67ZM47.67-95.34h71.5v-71.5h-71.5Z"/>'
           '<path transform="translate(198.31,197.47)" d="M0-23.83V-190.67H47.67v23.83H71.5V-143H95.34v23.83h23.83v-71.5h47.67v166.84H119.17V-71.5H95.34V-95.34H71.5v-23.83H47.67v95.34Z"/></g></svg>')

def pn_pin():
    """the locked PN pixel map marker (Pneuma Nomads/Brand/Graphics/pixel pin/)"""
    rows = ['...#####...', '.##h#####d.', '##h######dd', '##h#ooo##dd', '###ooooo#dd', '###ooooo#dd', '###ooooo#dd',
            '####ooo##dd', '.########d.', '.#######dd.', '..######d..', '...####d...', '....##d....', '.....d.....']
    col = {'#': '#b8645a', 'h': '#d48a7f', 'd': '#8f4a42', 'o': '#fff4d9'}
    r = "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{col[c]}"/>' for y, row in enumerate(rows) for x, c in enumerate(row) if c in col)
    return f'<svg class="pin" viewBox="0 0 11 14" shape-rendering="crispEdges" aria-hidden="true">{r}</svg>'

def road_page():
    """pneuma nomads, in its own look (brand sheet: Pneuma Nomads/Brand/brand-sheet.html): a drive you scroll. You ride along with
    the truck and the fifth wheel: out of the gate, south to the water, and home again to the same gate, where the last card
    leads into the walk (the home page). The walk's last stop leads here, so the two pages make one loop.
    The 3D picture is road/roadworld.js, drawn by the walk's print engine and driven by walk/walk.js. The look is road/road.css.
    Every stop is real html, so the links work with scripts off and when a browser can't draw the world.
    The stop ids are the world's stop ids (road/roadworld.js STOP_IDS), so keep the two in step."""
    base = "../"; v = ROAD_LATEST
    title = "Pneuma Nomads | Chad & Daniel on the Road"
    desc = "Chad and Daniel's winter travel videos. Summers on our land in Central New York, winters in the fifth wheel following the warm air south."
    vlog_url = f"https://www.youtube.com/watch?v={v['id']}"
    ext = lambda t, u, solid=False: f'<a class="btn{" solid" if solid else ""}" href="{u}" target="_blank" rel="noopener">{e(t)}</a>'
    loc = lambda t, u, solid=False: f'<a class="btn{" solid" if solid else ""}" href="{base}{u}">{e(t)}</a>'
    # four boards on the signpost, four ways to follow. each row carries its board's colour.
    follow = [("youtube", PN_YT, "the road videos", "brick"), ("instagram", PN_IG, "photos from the road", "mustard"),
              ("tiktok", PN_TT, "short clips", "sage"), (PN_SPOTIFY_TEXT, PN_SPOTIFY, "what we play in the truck", "denim")]
    rows = "".join(f'<a class="lnk" style="--c:var(--{c})" href="{u}" target="_blank" rel="noopener"><b>{e(n)}</b><span>{e(d)}</span><i aria-hidden="true">&gt;</i></a>' for n, u, d, c in follow)
    stops = [
        {"id": "vlog", "name": "the latest vlog", "where": "the hills · morning", "side": "left",
         "alt": "A print of a pickup truck and fifth wheel camper pulled over under a big roadside movie screen on a hilltop in fall colour, with a map pin floating over the screen.",
         "body": f"""<p>Our newest video from the road. Pull over and watch.</p>
        <a class="vlog" href="{vlog_url}" target="_blank" rel="noopener">
          <span class="thumb">{pic(base, v['img'], v['title'], (330, 390))}<span class="play" aria-hidden="true"></span></span>
          <span class="meta"><span class="place">{pn_pin()}{e(v['place'])}</span><span class="sub">{e(v['label'])} · {e(v['len'])} · {e(v['title'])}</span></span>
        </a>""",
         "links": ext("watch it on youtube", vlog_url, True) + ext("all the road videos", PN_YT)},
        {"id": "follow", "name": "follow along", "where": "the pines · midday", "side": "left",
         "alt": "A print of the truck and camper pulled up at a wooden signpost with four coloured boards pointing four ways, on a road through pine woods.",
         "body": f"""<p>Four signs, four ways to come along. The long videos go up on YouTube first.</p>
        <div class="links">{rows}</div>""",
         "links": ""},
        {"id": "market", "name": "the market", "where": "a roadside market · afternoon", "side": "left",
         "alt": "A print of the truck and camper pulled off at a small roadside market: three pop up tents in a gravel lot. The middle one has a Same Old Samsara banner, a crewneck, a hoodie and a tee on a rail, and a beanie and a board of jewelry on the table.",
         "body": f"""<p>Pull over, there's a market. The middle tent is ours, with a few things we designed and the jewelry Chad makes by hand. Tap something to see it up close.</p>
        {stand_tiles(base)}""",
         "links": loc("see it all", "wear/", True) + ext("our etsy shop", SHOP)},
        {"id": "gas", "name": "gas", "where": "last gas · afternoon", "side": "left",
         "alt": "A print of the truck and camper pulled in at an old red gas pump with a lit globe, under a giant coffee cup on a pole, with the afternoon sun behind them.",
         "body": "<p>The truck runs on gas. We run on coffee. If the videos are worth a cup to you, here's the jar.</p>",
         "links": ext("buy us a coffee", PN_COFFEE, True)},
        {"id": "winter", "name": "winter", "where": "somewhere warm · sunset", "side": "left",
         "alt": "A print of the truck and camper parked by the water at sunset, with two camp chairs facing the sun, palm trees, and a small road sign with a house on it.",
         "body": "<p>This is the warm air we were following. New roads, new towns, a new view out the window every few weeks. We film all winter and post as we go.</p>",      # Chad, Nov 16: nothing about parking by the water. most weeks we aren't
         # the main button is the newest vlog (the same ROAD_LATEST link as the vlog stop), with a smaller subscribe button under it
         "stack": True,
         "links": ext("watch the latest vlog", vlog_url, True)
                  + f'<a class="btn small" href="{PN_YT}?sub_confirmation=1" target="_blank" rel="noopener">subscribe on youtube</a>'},
        {"id": "home", "name": "home again", "where": "the gate · first light", "side": "right",      # the gate is on the left of the road: the words go right
         "alt": "A print of the truck and camper turning in at an open wooden gate at first light in spring, with a mailbox by the road and a map pin floating over the gate.",
         "body": "<p>Come spring we drive it all back. Summers we're home on 34 acres in Central New York, building a homestead and filming it. That half is called Same Old Samsara, and it starts right here at the gate.</p>",
         "links": loc("walk the land", "", True) + loc("watch the land", "films/") + loc("jewelry", "wear/#jewelry") + loc("patterns", "patterns/")},
    ]
    still = lambda n, sid, alt, lazy=True: pic(base, f"images/road/{n}-{sid}.webp", alt, (330, 620), cls="still", lazy=lazy)
    trail = "".join(f'<li><a href="#stop-{st["id"]}" data-go="{i}"><i aria-hidden="true"></i><span>{e(st["name"])}</span></a></li>' for i, st in enumerate(stops, 1))
    # a stop's buttons. "stack" puts them one under the other (the winter stop: the vlog, then a smaller subscribe button)
    btns = lambda st: ('<div class="btns' + (" stack" if st.get("stack") else "") + '">' + st["links"] + "</div>") if st["links"] else ""
    cards = "".join(f"""
  <article class="stop {st['side']}" id="stop-{st['id']}" data-stop="{i}">
    {still(i, st['id'], st['alt'])}
    <div class="card">
      <div class="bar"><span>log {i} of {len(stops)}</span><span>{e(st['where'])}</span></div>
      <div class="in">
        <h2>{e(st['name'])}</h2>
        {st['body']}
        {btns(st)}
      </div>
    </div>
  </article>""" for i, st in enumerate(stops, 1))
    six = '<div class="stripe" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></div>'
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": "Pneuma Nomads", "url": SITE + "/road/", "description": desc,
          "isPartOf": {"@type": "WebSite", "name": "Same Old Samsara", "url": SITE + "/"}, "sameAs": [PN_YT, PN_IG, PN_TT]}
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{SITE}/road/">
<meta name="theme-color" content="#2e2d2b">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Pneuma Nomads">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/road/">
<meta property="og:image" content="{SITE}/{v['img']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="{base}images/road/pn-favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323&family=Work+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{base}road/road.css?v={ver('road/road.css')}">
{WALK_SWITCH.format()}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">skip to the links</a>
<header class="top">
  <a class="brand" href="{base}road/" aria-label="Pneuma Nomads">{pn_pin()}<span>pneuma nomads</span></a>
  <nav aria-label="more"><a href="{PN_YT}" target="_blank" rel="noopener">youtube</a><a href="{base}">the land</a></nav>
</header>
<main id="main">
<section class="walk" id="walk" aria-label="the road south, and home again" data-scene="../road/roadworld.js" data-film="{base}{variant(v['img'], 480)}" data-art="{base}walk/stand-art.webp?v={ver('walk/stand-art.webp')}">
<nav class="trail" aria-label="stops on the road"><div class="trail-in">
  <ol id="trail-list">
    <li><a href="#walk" data-go="0"><i aria-hidden="true"></i><span>leaving</span></a></li>
    {trail}
  </ol>
</div></nav>
<div class="walk-view">
  <canvas class="walk-gl" aria-hidden="true"></canvas>
  <div class="walk-hot"></div>
  <p class="walk-say" role="status"></p>
</div>
<div class="walk-stops">
  <header class="stop gate right" id="stop-leave" data-stop="0">
    {still(0, "leave", "A print of a pickup truck pulling a fifth wheel camper out of a gate and onto a country road at first light. Bare trees, frost on the grass, and hills far off.", lazy=False)}
    <div class="gate-text">
      <div class="bar" aria-hidden="true"><span>travel log</span><span>heading: south</span></div>
      <div class="in">
        <span class="mark">{PN_MARK}</span>
        <h1 aria-label="Pneuma Nomads"><span id="word" aria-hidden="true">Pneuma Nomads</span><span class="cur" aria-hidden="true"></span></h1>
        {six}
        <p class="tag">following the warm air.</p>
        <p class="def">We're Chad and Daniel. Summers we live on our land in Central New York, and winters we hitch up the fifth wheel with our cat Lucy and our dog Miley and head south. This is where the road videos live.</p>
        <div class="btns">{ext("watch the latest vlog", vlog_url, True)}{ext("all the road videos", PN_YT)}</div>
      </div>
    </div>
    <p class="walk-hint"><span class="on">scroll to drive south</span><span class="off">the road, stop by stop</span>
      <span class="try">this is the still version, because your device asks for less motion. <a href="?walk">show the moving one</a></span></p>
  </header>{cards}
  <div class="stop end" id="stop-end">
    <div class="end-text">
      <p class="tag">the same old cycle.</p>
      <p>Out in the fall, home in the spring.</p>
      <div class="btns"><a class="btn solid" href="{base}">walk the land</a><a class="btn" href="#walk" data-again>drive it again</a></div>
    </div>
  </div>
</div>
</section>
</main>
<footer>
  {six}
  <p>Pneuma Nomads is part of the <a href="{base}">Same Old Samsara</a> family. &copy; <span id="y">2026</span></p>
</footer>
<script>
(function(){{
  document.getElementById('y').textContent = new Date().getFullYear();
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var el = document.getElementById('word'), t = el.textContent, i = 0; el.textContent = '';
  (function step(){{ if (i >= t.length) return; el.textContent += t[i++]; setTimeout(step, (1000/14) * (0.7 + Math.random()*0.6)); }})();
}})();
</script>
{stand_card(base)}
<script type="module" src="{base}walk/walk.js?v={ver('walk/walk.js')}"></script>
</body>
</html>
"""

# ---------------- recipes ----------------
# what we cook. one dict per recipe, newest first. amounts are written the way you'd say them (fractions, not decimals).
RECIPES = [
    {"slug": "maple-pecan-sweet-potato-mash", "name": "maple pecan sweet potato mash", "date": "2026-11-03",
     "blurb": "Creamy sweet potatoes baked under toasted pecans and a drizzle of maple syrup.",
     "story": "I made this for a friend and they asked for the recipe. There wasn't one. I just went by feel, so this is my best guess at what I did. Taste as you go and make it yours.",
     "serves": 6, "prep": 20, "cook": 40, "season": "fall",
     "ingredients": ["3 lb sweet potatoes, peeled and cut into chunks", "4 tbsp butter, softened", "⅓ cup maple syrup",
                     "⅓ cup heavy cream or milk", "1 tsp cinnamon", "¼ tsp nutmeg", "½ tsp salt", "¾ cup pecans",
                     "2 tbsp maple syrup, for drizzling"],
     "steps": ["Preheat the oven to 350°F and butter an 8x8 or 9x9 baking dish.",
               "Boil the sweet potatoes in salted water until fork tender, about 15 minutes.",
               "Drain well and let them steam dry in the pot for a couple of minutes, so the mash isn't watery.",
               "Mash with the butter, maple syrup, cream, cinnamon, nutmeg and salt. Taste and adjust.",
               "Spread it into the dish. Scatter the pecans on top and drizzle with the rest of the maple syrup.",
               "Bake about 25 minutes, until it's hot and the pecans are toasted."],
     "notes": ["Make ahead: put it together a day early, keep it in the fridge, and add 10 minutes to the bake.",
               "No nutmeg? 1½ tsp pumpkin pie spice works in place of both spices."]},
]

def recipe_ld(r):
    return {"@context": "https://schema.org", "@type": "Recipe", "name": r["name"].title(), "description": r["blurb"],
            "author": {"@type": "Person", "name": "Chad Riley"}, "datePublished": r["date"],
            "recipeYield": f"{r['serves']} servings", "prepTime": f"PT{r['prep']}M", "cookTime": f"PT{r['cook']}M",
            "totalTime": f"PT{r['prep'] + r['cook']}M", "recipeCategory": "Side dish", "keywords": f"{r['season']}, sweet potato, maple",
            "recipeIngredient": r["ingredients"],
            "recipeInstructions": [{"@type": "HowToStep", "text": t} for t in r["steps"]],
            "url": f"{SITE}/recipes/{r['slug']}/"}

def recipe_card(r, href):
    return f"""<a class="rcard reveal" href="{href}">
  <span class="label">{e(r['season'])} · serves {r['serves']} · {r['prep'] + r['cook']} min</span>
  <strong>{e(r['name'])}</strong><span>{e(r['blurb'])}</span></a>"""

def recipes_page():
    base = "../"
    cards = "".join(recipe_card(r, f"{r['slug']}/") for r in RECIPES)
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <p class="label kicker"><a href="{base}make/">make</a> · the kitchen</p><h1>recipes</h1><p class="tag">what we're cooking.</p>
  <p class="def">Nothing fancy. Mostly made by feel, then written down after so friends can make it too.</p>
</div></section>
<section class="section"><div class="wrap">{section_head("the recipe box", f"{len(RECIPES)} so far")}
  <div class="rcards">{cards}</div>
</div></section>"""
    return page("Recipes | Same Old Samsara", "Simple, cozy recipes from Chad and Daniel, mostly made by feel and written down after.",
                base, "recipes/", body, here="make/")

def recipe_detail(r):
    base = "../../"
    ings = "".join(f'<li><label><input type="checkbox"><span>{e(i)}</span></label></li>' for i in r["ingredients"])
    steps = "".join(f"<li>{e(t)}</li>" for t in r["steps"])
    notes = "".join(f"<p>{e(n)}</p>" for n in r["notes"])
    body = f"""<section class="hero small"><div class="wrap hero-text">
  <p class="label kicker"><a href="{base}recipes/">recipes</a> · {e(r['season'])}</p><h1>{e(r['name'])}</h1><p class="tag">{e(r['blurb'])}</p>
  <div class="rfacts"><span><b>{r['serves']}</b><i class="label">servings</i></span><span><b>{r['prep']}</b><i class="label">min prep</i></span><span><b>{r['cook']}</b><i class="label">min cook</i></span></div>
</div></section>
<section class="section recipe"><div class="wrap">
  <p class="lede reveal">{e(r['story'])}</p>
  <div class="rgrid">
    <div class="ring-card reveal"><h2>ingredients</h2><p class="label">tap to check off as you go</p><ul class="ings">{ings}</ul></div>
    <div class="reveal"><h2>steps</h2><ol class="steps">{steps}</ol>
      <div class="note"><span class="label">notes</span>{notes}</div>
      <div class="btns"><button type="button" class="btn" onclick="window.print()">print it</button><a class="btn" href="{base}recipes/">all recipes</a></div></div>
  </div>
</div></section>"""
    return page(f"{r['name'].title()} | Same Old Samsara Recipes", r["blurb"].capitalize(), base, f"recipes/{r['slug']}/", body,
                here="make/", jsonld=[recipe_ld(r)])

def notfound():
    base = "/"
    body = f"""<section class="hero"><div class="ring-wrap" aria-hidden="true"><div class="ring"></div></div>
<div class="wrap hero-text"><p class="label kicker">404</p><h1>back around again.</h1><p class="tag">this page isn't here.</p>
<p class="def">You went all the way around the wheel and ended up where you started. Same old cycle.</p>
<div class="btns center"><a class="btn solid" href="/">home</a><a class="btn" href="/patterns/">patterns</a><a class="btn" href="/land/">the land</a></div></div></section>"""
    return page("Not Here | Same Old Samsara", "This page isn't here.", base, "404.html", body, noindex=True)

def old_patterns_redirect():
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Beading Patterns | Same Old Samsara</title>
<link rel="canonical" href="{SITE}/patterns/"><meta name="robots" content="noindex, follow"><meta http-equiv="refresh" content="0; url=patterns/"></head>
<body><p>the patterns moved to <a href="patterns/">sameoldsamsara.xyz/patterns</a>.</p></body></html>
"""

def llms_txt():
    lines = ["# Same Old Samsara", "",
             "> The creative outlet of Chad and Daniel: a documentary series about building a homestead on 34 acres in Central New York, handmade beaded jewelry (Etsy: sameoldsamsara), and free brick stitch and bead loom beading patterns. Motto: the same old cycle.", "",
             "Headings on this site are lowercase on purpose. Prices are in USD.", "",
             "## Films", f"- [Films]({SITE}/films/): {DOC_LINE} {FILMS_NEXT}", f"- [YouTube channel]({YT}): Same Old Samsara, a season a year. Season 1 is 2026."]
    lines += [f"- [{x['label'].title()}: {x['title']}](https://www.youtube.com/watch?v={x['id']}) ({x['len']}): {x['blurb']}" for x in reversed(EPISODES)]
    lines += ["", "## Make", f"- [Make]({SITE}/make/): everything we make in one place, beading patterns and recipes so far.", "", "## Beading patterns", f"PDF patterns, all free (leave an email to download). Full library: {SITE}/patterns/", ""]
    for p in pattern_order():
        if p.get("free"):
            lines.append(f"- [{p['name']}]({SITE}/patterns/{slug(p)}/): free {p['type']} pattern. {p['blurb']}")
    lines += ["", "## Tools", f"- [The field guide]({SITE}/land/#field-guide): the animals, plants and fungi found on the land so far, as a small guessing game.", f"- [The bead lab]({SITE}/bead-lab/): free in-browser brick stitch designer. Toho 11/0 colors, mirror mode, exports a word chart.", "",
              "## Recipes"] + [f"- [{r['name'].title()}]({SITE}/recipes/{r['slug']}/): {r['blurb']}" for r in RECIPES] + ["",
              "## Wear", f"- [Wear]({SITE}/wear/): the apparel we designed, with prices and fit, and the jewelry Chad makes by hand, with photos. Each piece links to its Etsy listing.",
              f"- [Same Old Samsara on Etsy]({SHOP}): apparel we designed, made to order (a mushroom collage crewneck, a crow hoodie, a crow tee and a beanie with our name stitched on it), and handmade beaded earrings, bracelets and necklaces.", f"- [Depop]({DEPOP})", "",
              "## About", f"- [About]({SITE}/about/): who we are.", f"- [Say hi]({SITE}/say-hi/): how to write to us, and the newsletter.", f"- [The land]({SITE}/land/): 34 acres of meadow, woods and river in Central New York, bought in September 2026. The exact location is private.",
              f"- Winter travel channel: [Pneuma Nomads]({PN})", "",
              "## Social", f"- YouTube: {YT}", f"- Instagram: {IG}", f"- TikTok: {TT}", f"- Pinterest: {PIN}", ""]
    return "\n".join(lines)

def robots_txt():
    return f"""# everyone's welcome, people and AI agents. the same old cycle.
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-User
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /

Sitemap: {SITE}/sitemap.xml
"""

def sitemap(paths):
    urls = "".join(f"<url><loc>{SITE}/{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'

def use_bird_stills():
    """the walk's still prints have the bird in them, so there is a set for each bird. put the chosen set in images/walk/."""
    assert BIRD in ("crow", "raven"), BIRD
    for src in sorted((ROOT / "images/birds" / BIRD).glob("*.webp")):
        dst = ROOT / "images/walk" / src.name
        if not dst.exists() or dst.read_bytes() != src.read_bytes(): shutil.copyfile(src, dst)

# Cloudflare Web Analytics (Chad, Nov 27). No cookies. It goes on every page, right before </body>, so it is added
# here where the pages are written and no page can miss it. To take it off the site: empty this string and rebuild.
ANALYTICS = """<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "a442044bfcf34115afd3ebe7cce36752"}'></script><!-- End Cloudflare Web Analytics -->"""


def write(rel, text):
    if str(rel).endswith(".html") and ANALYTICS:
        assert text.count("</body>") == 1 and "cloudflareinsights" not in text, rel
        text = text.replace("</body>", ANALYTICS + "\n</body>")
    f = ROOT / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)

def check_jewelry():
    """stock lives on Etsy, and so do the apparel prices shown on the wear page. so two things can go stale here: a piece that's gone,
    and a price that changed. say so when it's been a while."""
    age = (datetime.date.today() - datetime.date.fromisoformat(WEAR_CHECKED)).days
    if age > 30:
        print(f"!! the apparel + jewelry were last checked {age} days ago ({WEAR_CHECKED}). open each one on Etsy, take out any that are gone, fix any apparel price that changed, and bump WEAR_CHECKED.")

if __name__ == "__main__":
    copy_pattern_images()
    use_bird_stills()
    write("index.html", home())
    for v in ("ig", "yt", "pin"): write(f"{v}/index.html", home(v))
    write("land/index.html", land_page())
    write("films/index.html", films_page())
    write("wear/index.html", wear_page())
    write("say-hi/index.html", say_hi_page())
    write("jewelry/index.html", moved("Jewelry", "../wear/#jewelry", "wear/"))
    write("shop/index.html", moved("Shop", "../wear/", "wear/"))
    write("contact/index.html", moved("Say Hi", "../say-hi/", "say-hi/"))
    write("make/index.html", make_page())
    write("patterns/index.html", patterns_page())
    paged = [p for p in PATTERNS if has_page(p)]
    for p in paged: write(f"patterns/{slug(p)}/index.html", pattern_detail(p))
    write("bead-lab/index.html", beadlab_page())
    write("field-guide/index.html", fieldguide_moved())
    write("about/index.html", about_page())
    write("recipes/index.html", recipes_page())
    for r in RECIPES: write(f"recipes/{r['slug']}/index.html", recipe_detail(r))
    write("road/index.html", road_page())
    write("go/index.html", go_page())
    write("404.html", notfound())
    write("beadingpatterns.html", old_patterns_redirect())
    write("llms.txt", llms_txt())
    write("robots.txt", robots_txt())
    write("sitemap.xml", sitemap(["", "films/", "make/", "wear/", "land/", "road/", "say-hi/", "patterns/", "bead-lab/", "about/", "recipes/"] + [f"patterns/{slug(p)}/" for p in paged] + [f"recipes/{r['slug']}/" for r in RECIPES]))
    for night in ("", "-night"): variant(f"images/walk/0-gate{night}.webp", 720)      # walk.css paints these behind the walk on a phone
    variant("images/road/0-leave.webp", 720)                                         # and road.css paints this one behind the road
    check_jewelry()
    print("built", 18 + len(paged) + len(RECIPES), "pages")
