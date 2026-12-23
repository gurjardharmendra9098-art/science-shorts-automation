#!/usr/bin/env python3
# Daily Science Shorts: unique Hindi script + procedural 2D animation.
# Requires: Pillow, gTTS, FFmpeg. Optional: GEMINI_API_KEY for fresh AI-generated topics.
import os, json, re, math, random, hashlib, subprocess, urllib.request, urllib.error, shutil
from pathlib import Path
from datetime import datetime, timezone
from gtts import gTTS  # fallback only; male voice uses edge-tts
import asyncio
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(".")
OUT = ROOT / "output"
FRAMES = OUT / "frames"
HISTORY = ROOT / "topic_history.json"
WIDTH, HEIGHT, FPS = 540, 960, 12
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
# Indian Hindi male neural voice (Microsoft Edge TTS)
MALE_VOICE = os.getenv("TTS_VOICE", "hi-IN-MadhurNeural")

# Curated fallback bank. The history file prevents reuse across successful runs.
FACTS = [
 {"title":"ऑक्टोपस के तीन दिल क्यों होते हैं?","script":"क्या आप जानते हैं कि ऑक्टोपस के तीन दिल होते हैं? इनमें से दो दिल खून को गलफड़ों तक पहुँचाते हैं, जबकि तीसरा दिल शरीर के बाकी हिस्सों में खून पहुँचाता है। समुद्र में रहने वाला यह जीव अपनी बनावट से वैज्ञानिकों को भी हैरान करता है।","visual":"octopus"},
 {"title":"शुक्र ग्रह का दिन साल से लंबा क्यों है?","script":"शुक्र ग्रह पर एक दिन उसके एक साल से भी लंबा होता है। शुक्र अपनी धुरी पर एक चक्कर लगभग 243 पृथ्वी दिनों में पूरा करता है, जबकि सूर्य की परिक्रमा लगभग 225 दिनों में करता है। इसलिए वहाँ का एक दिन उसके साल से बड़ा है।","visual":"venus"},
 {"title":"अंतरिक्ष में आवाज़ क्यों नहीं सुनाई देती?","script":"आवाज़ को एक जगह से दूसरी जगह पहुँचने के लिए हवा, पानी या किसी ठोस माध्यम की जरूरत होती है। अंतरिक्ष में बहुत कम पदार्थ है, इसलिए सामान्य ध्वनि वहाँ वैसे यात्रा नहीं कर पाती जैसे पृथ्वी पर करती है। इसीलिए अंतरिक्ष यात्रियों को रेडियो से बात करनी पड़ती है।","visual":"space"},
 {"title":"हमें छींक क्यों आती है?","script":"जब धूल या कोई उत्तेजक कण नाक के अंदर जाता है, तो शरीर उसे बाहर निकालने के लिए छींक की प्रतिक्रिया करता है। यह हमारी नाक और साँस के रास्ते को साफ रखने में मदद करने वाली प्राकृतिक सुरक्षा प्रक्रिया है।","visual":"sneeze"},
 {"title":"समुद्र का पानी नीला क्यों दिखता है?","script":"समुद्र का पानी नीला दिखने का एक कारण यह है कि पानी लाल रोशनी को नीली रोशनी की तुलना में अधिक सोखता है। नीली रोशनी अपेक्षाकृत अधिक लौटकर हमारी आँखों तक पहुँचती है। आसमान का प्रतिबिंब भी समुद्र के रंग को प्रभावित कर सकता है।","visual":"ocean"},
 {"title":"बर्फ पानी पर क्यों तैरती है?","script":"ज्यादातर ठोस पदार्थ अपने तरल रूप से ज्यादा घने होते हैं, लेकिन पानी इसका खास अपवाद है। जमते समय पानी के अणु खुली संरचना बनाते हैं, जिससे बर्फ का घनत्व कम हो जाता है। इसी वजह से बर्फ पानी पर तैरती है।","visual":"ice"},
 {"title":"चाँद का आकार रोज़ क्यों बदलता दिखता है?","script":"चाँद अपना आकार वास्तव में नहीं बदलता। सूर्य हमेशा उसके आधे हिस्से को रोशन करता है। पृथ्वी से हमें उस रोशन हिस्से का जितना भाग दिखाई देता है, उसी के अनुसार अमावस्या, अर्धचंद्र और पूर्णिमा जैसी कलाएँ दिखती हैं।","visual":"moon"},
 {"title":"पेड़ दिन में ऑक्सीजन कैसे बनाते हैं?","script":"हरे पौधे प्रकाश संश्लेषण नाम की प्रक्रिया करते हैं। वे सूर्य की रोशनी की ऊर्जा का उपयोग करके पानी और कार्बन डाइऑक्साइड से शर्करा बनाते हैं। इस प्रक्रिया में ऑक्सीजन भी बाहर निकलती है। यही प्रक्रिया पृथ्वी पर जीवन के लिए बेहद महत्वपूर्ण है।","visual":"plant"},
 {"title":"गिरगिट रंग क्यों बदलता है?","script":"गिरगिट रंग बदलकर अपने आसपास के वातावरण से संवाद कर सकता है। उसकी त्वचा की विशेष कोशिकाएँ प्रकाश के परावर्तन को बदलती हैं। रंग बदलना तापमान और मनोदशा से भी जुड़ा हो सकता है, केवल छिपने के लिए नहीं।","visual":"chameleon"},
 {"title":"बिजली चमकने के बाद गरज क्यों सुनाई देती है?","script":"बिजली की चमक हवा को बहुत तेजी से गर्म करती है। गर्म हवा अचानक फैलती है और आसपास की हवा में ध्वनि तरंगें पैदा होती हैं। यही आवाज़ हमें बादलों की गरज के रूप में सुनाई देती है। रोशनी आवाज़ से तेज चलती है, इसलिए चमक पहले दिखती है।","visual":"lightning"},
 {"title":"मधुमक्खियाँ फूलों का रास्ता कैसे बताती हैं?","script":"मधुमक्खियाँ भोजन मिलने की जगह की जानकारी दूसरी मधुमक्खियों तक पहुँचाने के लिए विशेष नृत्य करती हैं। उनके नृत्य की दिशा और अवधि से दूसरी मधुमक्खियों को फूलों की दिशा और दूरी का संकेत मिल सकता है।","visual":"bee"},
 {"title":"हमारी हड्डियाँ खुद को कैसे ठीक करती हैं?","script":"हड्डियाँ निर्जीव डंडे नहीं हैं। उनमें जीवित कोशिकाएँ होती हैं जो लगातार पुरानी हड्डी को हटाने और नई हड्डी बनाने का काम करती हैं। चोट लगने पर यही प्राकृतिक प्रक्रिया हड्डी को ठीक करने में मदद करती है।","visual":"bone"},
 {"title":"आसमान में इंद्रधनुष कैसे बनता है?","script":"जब सूर्य की रोशनी पानी की छोटी बूंदों में प्रवेश करती है, तो वह मुड़ती है, अंदर परावर्तित होती है और अलग-अलग रंगों में बँट जाती है। लाखों बूंदों से आने वाली रोशनी मिलकर हमें इंद्रधनुष दिखाती है।","visual":"rainbow"},
 {"title":"चींटियाँ एक-दूसरे से बात कैसे करती हैं?","script":"चींटियाँ मुख्य रूप से रासायनिक संकेतों यानी फेरोमोन की मदद से जानकारी देती हैं। वे जमीन पर गंध का रास्ता छोड़ सकती हैं, जिससे दूसरी चींटियाँ भोजन या घोंसले तक पहुँचती हैं।","visual":"ant"},
 {"title":"पृथ्वी का चुंबकीय क्षेत्र हमें कैसे बचाता है?","script":"पृथ्वी के भीतर पिघली धातुओं की गति से चुंबकीय क्षेत्र बनता है। यह क्षेत्र अंतरिक्ष से आने वाले आवेशित कणों के एक हिस्से को मोड़ने में मदद करता है। इसी कारण पृथ्वी के आसपास एक प्राकृतिक सुरक्षा कवच जैसा प्रभाव बनता है।","visual":"earth"},
 {"title":"बिल्लियों की आँखें अँधेरे में क्यों चमकती हैं?","script":"बिल्लियों की आँखों के पीछे एक परावर्तक परत होती है, जिसे टैपेटम ल्यूसिडम कहते हैं। यह उपलब्ध रोशनी को फिर से रेटिना की ओर लौटा सकती है, जिससे कम रोशनी में देखने में मदद मिलती है और आँखें चमकती दिखाई देती हैं।","visual":"cat"},
 {"title":"पानी की बूंद गोल क्यों बनती है?","script":"पानी के अणु एक-दूसरे को आकर्षित करते हैं। सतह पर यह आकर्षण सतही तनाव पैदा करता है। छोटी पानी की बूंद अपने सतह क्षेत्र को कम रखने की कोशिश करती है, इसलिए वह लगभग गोल आकार लेती है।","visual":"water"},
 {"title":"ज्वालामुखी से लावा क्यों निकलता है?","script":"पृथ्वी के अंदर बहुत गर्म पिघली चट्टान को मैग्मा कहते हैं। जब यह सतह तक पहुँचती है, तो इसे लावा कहा जाता है। गैसों का दबाव और पृथ्वी की अंदरूनी हलचल ज्वालामुखी गतिविधि में भूमिका निभाते हैं।","visual":"volcano"},
 {"title":"हमारी पृथ्वी पर मौसम क्यों बदलते हैं?","script":"पृथ्वी की धुरी थोड़ी झुकी हुई है। सूर्य की परिक्रमा करते समय साल के अलग-अलग हिस्सों में पृथ्वी के क्षेत्रों को धूप अलग कोण और अवधि तक मिलती है। इसी वजह से ऋतुएँ बदलती हैं।","visual":"earth"},
 {"title":"डॉल्फिन आवाज़ से रास्ता कैसे पहचानती है?","script":"डॉल्फिन इकोलोकेशन नाम की क्षमता का उपयोग करती हैं। वे ध्वनि संकेत भेजती हैं और लौटकर आने वाली प्रतिध्वनि से आसपास की वस्तुओं की दूरी, दिशा और आकार के बारे में जानकारी ले सकती हैं।","visual":"dolphin"},
 {"title":"पत्तियाँ हरी क्यों दिखाई देती हैं?","script":"पत्तियों में क्लोरोफिल नाम का हरा वर्णक होता है। यह प्रकाश संश्लेषण के लिए लाल और नीली रोशनी को अधिक अवशोषित करता है, जबकि हरी रोशनी का बड़ा हिस्सा परावर्तित होता है। इसलिए हमारी आँखों को पत्तियाँ हरी दिखती हैं।","visual":"plant"},
 {"title":"हवाई जहाज आसमान में कैसे उड़ता है?","script":"हवाई जहाज के पंख हवा के साथ इस तरह काम करते हैं कि पंखों के आसपास दबाव का अंतर और नीचे की ओर हवा को मोड़ने का प्रभाव पैदा होता है। इससे ऊपर की ओर उठाने वाला बल बनता है। इंजन विमान को आगे बढ़ाते हैं।","visual":"plane"},
 {"title":"समुद्र में ज्वार-भाटा क्यों आता है?","script":"समुद्र के ज्वार-भाटे का मुख्य कारण चाँद और सूर्य का गुरुत्वाकर्षण है। चाँद का प्रभाव खास तौर पर महत्वपूर्ण होता है। पृथ्वी के घूमने के साथ तटीय क्षेत्रों में समुद्र का स्तर नियमित रूप से ऊपर-नीचे होता है।","visual":"moon"},
 {"title":"बर्फीले इलाकों में ध्रुवीय भालू कैसे गर्म रहते हैं?","script":"ध्रुवीय भालुओं के शरीर पर घना फर और त्वचा के नीचे मोटी वसा की परत होती है। ये दोनों मिलकर शरीर की गर्मी को बनाए रखने में मदद करते हैं। उनका शरीर ठंडे वातावरण के अनुकूल बना है।","visual":"bear"},
 {"title":"मकड़ी अपना जाला कैसे बनाती है?","script":"मकड़ियाँ अपने शरीर में मौजूद रेशम बनाने वाली ग्रंथियों से तरल प्रोटीन निकालती हैं। बाहर आते ही यह रेशा मजबूत धागे में बदल जाता है। अलग-अलग तरह के धागों से मकड़ी जाला बनाती है।","visual":"spider"},
 {"title":"सूर्य हमें गर्मी और रोशनी कैसे देता है?","script":"सूर्य के केंद्र में हाइड्रोजन के नाभिक मिलकर हीलियम बनाते हैं। इस नाभिकीय संलयन प्रक्रिया में ऊर्जा निकलती है। यही ऊर्जा प्रकाश और गर्मी के रूप में अंतरिक्ष से होकर पृथ्वी तक पहुँचती है।","visual":"sun"},
 {"title":"पक्षी V आकार में क्यों उड़ते हैं?","script":"कुछ प्रवासी पक्षी V आकार में उड़ते हैं। इस व्यवस्था में आगे उड़ने वाला पक्षी हवा का प्रवाह बदलता है और पीछे के पक्षियों को ऊर्जा बचाने में मदद मिल सकती है। पक्षी बारी-बारी से आगे की जगह भी लेते हैं।","visual":"bird"},
 {"title":"काँच पारदर्शी क्यों होता है?","script":"सामान्य काँच दृश्य प्रकाश की अधिकतर तरंगदैर्ध्य को अपने आर-पार जाने देता है, इसलिए हमें उसके पार की चीजें दिखाई देती हैं। काँच में प्रकाश का व्यवहार उसकी रासायनिक संरचना और सतह पर भी निर्भर करता है।","visual":"glass"},
 {"title":"मानव शरीर में दिल लगातार कैसे धड़कता है?","script":"दिल की मांसपेशियों में विशेष कोशिकाएँ विद्युत संकेत बनाती हैं। ये संकेत दिल के अलग-अलग हिस्सों को क्रम से सिकुड़ने और ढीला होने का निर्देश देते हैं। इसी तालमेल से खून पूरे शरीर में पंप होता है।","visual":"heart"},
 {"title":"मंगल ग्रह लाल क्यों दिखाई देता है?","script":"मंगल की सतह और धूल में लौह ऑक्साइड यानी जंग जैसे पदार्थ मौजूद हैं। यह पदार्थ सूर्य की रोशनी को इस तरह परावर्तित करता है कि ग्रह लाल-भूरा दिखाई देता है। इसी कारण इसे लाल ग्रह भी कहा जाता है।","visual":"mars"},
]

def norm(s):
    return re.sub(r"[^a-z0-9अ-ह]", "", s.lower())

def load_history():
    if HISTORY.exists():
        try:
            data = json.loads(HISTORY.read_text(encoding="utf-8"))
            if isinstance(data, dict): return data
        except Exception: pass
    return {"used_titles": [], "used_hashes": [], "runs": []}

def ask_gemini(history):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key: return None
    used = history.get("used_titles", [])[-300:]
    prompt = f"""
Write ONE original Hindi science YouTube Short fact, 35-50 seconds spoken length.
Choose a topic not in this used-title list: {json.dumps(used, ensure_ascii=False)}.
Return ONLY valid JSON with keys title, script, visual, fact_check_note, sources.
Rules: scientifically careful, no invented statistics, explain uncertainty if needed;
script in natural simple Hindi, no markdown, 75-105 Hindi words; visual must be one
of space, planet, ocean, animal, plant, weather, human_body, physics, earth.
sources must be 1-3 reputable URL strings supporting the main fact. Do not invent
URLs; if unsure, return an empty array. Avoid medical advice and sensational claims.
"""
    body = json.dumps({"contents":[{"parts":[{"text":prompt}]}],
                       "generationConfig":{"temperature":0.85,"responseMimeType":"application/json"}},
                      ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={key}",
        data=body, headers={"Content-Type":"application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        raw = payload["candidates"][0]["content"]["parts"][0]["text"]
        obj = json.loads(raw)
        title, script = str(obj["title"]).strip(), str(obj["script"]).strip()
        if len(script) < 180 or len(script) > 1200 or len(title) < 8: return None
        if norm(title) in {norm(x) for x in used}: return None
        obj["visual"] = str(obj.get("visual","space"))
        obj["sources"] = obj.get("sources", [])
        return obj
    except Exception as e:
        print("Gemini unavailable; using unused built-in topic:", str(e)[:220])
        return None

def choose_fact(history):
    candidate = ask_gemini(history)
    used = {norm(x) for x in history.get("used_titles", [])}
    hashes = set(history.get("used_hashes", []))
    if candidate:
        digest = hashlib.sha256(candidate["script"].encode("utf-8")).hexdigest()
        if norm(candidate["title"]) not in used and digest not in hashes:
            return candidate
    choices = [f for f in FACTS
               if norm(f["title"]) not in used
               and hashlib.sha256(f["script"].encode("utf-8")).hexdigest() not in hashes]
    if not choices:
        raise RuntimeError("All built-in topics are used. Add GEMINI_API_KEY or add more FACTS; refusing duplicate video.")
    return random.choice(choices)

def get_font(size, bold=True):
    paths = [
      "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
      "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
      "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]
    for p in paths:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, size)
            except Exception: pass
    return ImageFont.load_default()

def centered(draw, text, y, font, fill, width=WIDTH):
    try:
        box = draw.textbbox((0,0), text, font=font)
        x = max(12, (width - (box[2]-box[0]))//2)
        draw.text((x,y), text, font=font, fill=fill, stroke_width=1, stroke_fill=(5,12,30))
    except Exception: pass

def draw_scene(frame_no, total_frames, fact, seed):
    t = frame_no / FPS
    p = frame_no / max(1,total_frames)
    rng = random.Random(seed)
    im = Image.new("RGB", (WIDTH,HEIGHT), (7,13,35))
    d = ImageDraw.Draw(im)
    # Animated star/particle field
    for i in range(34):
        x = int((i*83 + t*(12+(i%4)*5)) % WIDTH)
        y = int((i*137 + math.sin(t*1.5+i)*22) % HEIGHT)
        r = 2 + (i%3)
        d.ellipse((x-r,y-r,x+r,y+r), fill=(65,145,210))
    # Animated moving orbit rings and central object
    cx, cy = WIDTH//2, 470
    d.ellipse((65,220,475,660), outline=(28,88,145), width=3)
    d.ellipse((110,265,430,615), outline=(22,66,120), width=2)
    visual = str(fact.get("visual","space")).lower()
    bob = int(math.sin(t*2.4)*18)
    if visual in ("space","planet","venus","mars","moon","earth","sun"):
        d.ellipse((cx-110,cy-110+bob,cx+110,cy+110+bob), fill=(40,115,190), outline=(145,220,255), width=5)
        # planet bands / continents
        d.arc((cx-90,cy-65+bob,cx+90,cy+75+bob), 190,350, fill=(105,190,225), width=10)
        d.ellipse((cx-35,cy-38+bob,cx+15,cy+12+bob), fill=(80,170,120))
        a=t*1.5
        ox=cx+int(math.cos(a)*185); oy=cy+int(math.sin(a)*105)
        d.ellipse((ox-20,oy-20,ox+20,oy+20), fill=(255,190,80), outline="white", width=3)
    elif visual in ("ocean","dolphin","water","ice"):
        for k in range(5):
            yy=cy-100+k*48+int(math.sin(t*3+k)*14)
            d.arc((35,yy,505,yy+85), 0,180, fill=(35,145+10*k,220), width=8)
        x=80+int((t*85)%380); y=cy-30+int(math.sin(t*2)*28)
        d.ellipse((x-65,y-35,x+65,y+35), fill=(70,190,220), outline=(210,250,255), width=4)
        d.polygon([(x+55,y),(x+95,y-35),(x+95,y+35)], fill=(70,190,220))
        d.ellipse((x+25,y-12,x+34,y-3), fill=(5,20,35))
    elif visual in ("plant","bee","ant","bird"):
        d.rectangle((cx-8,cy-5,cx+8,cy+155), fill=(55,155,90))
        for side in (-1,1):
            d.ellipse((cx-105 if side<0 else cx+5,cy-60+bob,cx-5 if side<0 else cx+105,cy+35+bob), fill=(55,180,105), outline=(160,240,165), width=4)
        d.ellipse((cx-32,cy-125+bob,cx+32,cy-60+bob), fill=(255,205,65))
        for k in range(3):
            x=60+int((t*70+k*160)%420); y=cy+int(math.sin(t*3+k)*65)
            d.ellipse((x-10,y-7,x+10,y+7), fill=(255,220,80))
    elif visual in ("heart","human_body","bone","sneeze","cat","chameleon","bear"):
        # Friendly cartoon face/mascot, animated arms and expression
        d.ellipse((cx-105,cy-115+bob,cx+105,cy+105+bob), fill=(245,175,110), outline=(255,225,185), width=5)
        d.ellipse((cx-55,cy-35+bob,cx-25,cy-5+bob), fill=(25,35,55))
        d.ellipse((cx+25,cy-35+bob,cx+55,cy-5+bob), fill=(25,35,55))
        d.arc((cx-40,cy+5+bob,cx+40,cy+65+bob), 10,170, fill=(120,35,45), width=5)
        arm=int(math.sin(t*4)*25)
        d.line((cx-90,cy+25+bob,cx-150,cy+arm), fill=(245,175,110), width=13)
        d.line((cx+90,cy+25+bob,cx+150,cy-arm), fill=(245,175,110), width=13)
        if visual=="heart":
            d.polygon([(cx,cy-165+bob),(cx-55,cy-210+bob),(cx-95,cy-180+bob),(cx-85,cy-125+bob),(cx,cy-65+bob),(cx+85,cy-125+bob),(cx+95,cy-180+bob),(cx+55,cy-210+bob)], fill=(230,55,85))
    else:
        # Generic moving 2D science object: orbiting circles and bouncing molecule
        for k in range(6):
            a=t*(1.0+k*.13)+k*math.pi/3
            x=cx+int(math.cos(a)*(65+k*12)); y=cy+int(math.sin(a)*(65+k*12))
            d.ellipse((x-22,y-22,x+22,y+22), fill=[(70,180,245),(255,180,70),(95,210,145)][k%3], outline="white", width=2)
        d.ellipse((cx-38,cy-38,cx+38,cy+38), fill=(245,100,100), outline="white", width=3)
    # Header and animated progress indicator
    d.rounded_rectangle((28,35,512,125), radius=24, fill=(12,48,88), outline=(65,170,220), width=3)
    centered(d, "SCIENCE EXPLAINED", 57, get_font(31), (245,250,255))
    # title area
    d.rounded_rectangle((28,730,512,900), radius=26, fill=(10,38,72), outline=(55,145,205), width=3)
    title = fact["title"]
    f = get_font(30)
    # simple line wrapping by character count for Devanagari
    words=title.split(); lines=[]; line=""
    for w in words:
        test=(line+" "+w).strip()
        if len(test)>25 and line: lines.append(line); line=w
        else: line=test
    if line: lines.append(line)
    for j,ln in enumerate(lines[:3]):
        centered(d,ln,755+j*43,f,(255,255,255))
    # Progress bar
    d.rounded_rectangle((35,920,505,934), radius=7, fill=(30,65,95))
    d.rounded_rectangle((35,920,35+int(470*p),934), radius=7, fill=(60,210,190))
    return im

def audio_seconds(path):
    if shutil.which("ffprobe"):
        try:
            out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)], text=True)
            return max(8.0,float(out.strip()))
        except Exception: pass
    return max(12.0, len(Path("output/script.txt").read_text(encoding="utf-8"))/7.5)

def main():
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg is missing. Install FFmpeg in the GitHub Actions workflow.")
    OUT.mkdir(exist_ok=True)
    history=load_history()
    fact=choose_fact(history)
    script=str(fact["script"]).strip()
    title=str(fact["title"]).strip()
    (OUT/"script.txt").write_text(script,encoding="utf-8")
    (OUT/"title.txt").write_text(title,encoding="utf-8")
    (OUT/"sources.json").write_text(json.dumps(fact.get("sources",[]),ensure_ascii=False,indent=2),encoding="utf-8")
    audio=OUT/"voice.mp3"
    # Use a natural, clear Indian Hindi male neural voice. Do not silently
    # fall back to gTTS because its voice gender cannot be reliably selected.
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError(
            "edge-tts is required for the requested male Hindi voice. "
            "Add 'edge-tts' to requirements.txt and install it in GitHub Actions."
        ) from exc

    async def make_male_voice():
        communicate = edge_tts.Communicate(
            text=script,
            voice=MALE_VOICE,
            rate="+0%",
            pitch="-1Hz",
            volume="+0%"
        )
        await communicate.save(str(audio))

    asyncio.run(make_male_voice())
    if not audio.exists() or audio.stat().st_size < 1000:
        raise RuntimeError("Male Hindi voice generation failed; refusing to render/upload.")
    duration=audio_seconds(audio)
    total_frames=int(math.ceil(duration*FPS))
    if FRAMES.exists(): shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)
    seed=int(hashlib.sha256(title.encode("utf-8")).hexdigest()[:8],16)
    for n in range(total_frames):
        frame=draw_scene(n,total_frames,fact,seed)
        frame.save(FRAMES/f"frame_{n:05d}.png", optimize=False)
        if n % 120 == 0: print(f"Rendering 2D animation: {n}/{total_frames}")
    video=OUT/"science-short.mp4"
    cmd=["ffmpeg","-y","-framerate",str(FPS),"-i",str(FRAMES/"frame_%05d.png"),
         "-i",str(audio),"-c:v","libx264","-preset","veryfast","-crf","23",
         "-pix_fmt","yuv420p","-r",str(FPS),"-c:a","aac","-b:a","128k",
         "-shortest","-movflags","+faststart",str(video)]
    subprocess.run(cmd,check=True)
    digest=hashlib.sha256(script.encode("utf-8")).hexdigest()
    history.setdefault("used_titles",[]).append(title)
    history.setdefault("used_hashes",[]).append(digest)
    history.setdefault("runs",[]).append({
      "title":title,"created_utc":datetime.now(timezone.utc).isoformat(),
      "video_sha256":hashlib.sha256(video.read_bytes()).hexdigest()
    })
    history["used_titles"]=history["used_titles"][-500:]
    history["used_hashes"]=history["used_hashes"][-500:]
    history["runs"]=history["runs"][-500:]
    HISTORY.write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding="utf-8")
    print("SUCCESS:",title)
    print("Video:",video)
    print("Duration:",round(duration,1),"seconds")
    print("Animation:",f"{WIDTH}x{HEIGHT} @ {FPS} FPS")

if __name__=="__main__":
    main()
