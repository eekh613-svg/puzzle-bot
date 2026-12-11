"""Writes the topic bank to scripts/*.json. Each topic is a real, well-known psychology finding.
Scene helpers keep the bank compact; run `python make_scripts.py` after editing."""
import json, os

os.makedirs("scripts", exist_ok=True)


def intro(say, red=()):
    return {"type": "intro", "say": say, "red": list(red), "voice": "af_heart", "reverb": True}


def text(say, red=(), female=False):
    d = {"type": "text", "say": say, "red": list(red)}
    if female: d.update(voice="af_heart", reverb=True)
    return d


def stage(say, word, pose="stand", prop=None, **kw):
    d = {"type": "stage", "say": say, "word": word, "pose": pose}
    if prop: d["prop"] = prop
    d.update(kw); return d


def crowd(say, word, sub=None, red_n=0, red_at=1.2, source=None):
    d = {"type": "crowd", "say": say, "word": word, "red_n": red_n, "red_at": red_at}
    if sub: d["sub"] = sub
    if source: d["source"] = source
    return d


def number(say, value, unit, word, red=False, fill=1.0, source=None, sub=None):
    d = {"type": "number", "say": say, "value": value, "unit": unit, "word": word, "red": red, "fill": fill}
    if source: d["source"] = source
    if sub: d["sub"] = sub
    return d


def outro(say, red):
    return text(say, red)


BANK = {
"spotlight_effect": ("You think everyone noticed. They didn't 🧠", "am_michael", [
    intro("You think everyone is watching you. They're not.", ["watching"]),
    stage("You walk into a room, and something about you feels embarrassing.", "EVERYONE SEES IT", "walk", "door", px=820),
    stage("So you spend the whole time thinking about it.", "OVERTHINKING", "slump", "clock", px=760),
    crowd("Researchers had students wear an embarrassing T-shirt into a room full of people.", "THE EXPERIMENT", "an embarrassing shirt"),
    number("The students guessed about half the room noticed.", "50%", "THEIR GUESS", "ESTIMATE", fill=0.5),
    number("In reality, only about a quarter did.", "25%", "REALITY", "ACTUALLY", red=True, fill=0.25, source="Gilovich, Medvec & Savitsky, 2000"),
    text("It's called the spotlight effect. You feel like you're on stage. Everyone else is busy thinking about themselves.", ["spotlight", "effect.", "themselves."], female=True),
    stage("So the next time you feel watched, remember: nobody is keeping score.", "NOBODY IS WATCHING", "cheer", "start", px=540),
    outro("Follow for more psychology that explains your life.", ["psychology"]),
]),
"choice_overload": ("Why more choices make you choose nothing 🧠", "am_fenrir", [
    intro("More options can make you do nothing at all.", ["nothing"]),
    stage("You open a menu with a hundred options.", "TOO MANY", "stand", "phone", px=760),
    stage("And somehow, you can't decide.", "STUCK", "slump", "phone", px=760),
    crowd("In a famous study, a grocery store set up a tasting table with twenty four flavors of jam.", "24 FLAVORS", "lots of people stopped"),
    number("But only three percent of those shoppers bought a jar.", "3%", "BOUGHT", "24 JAMS", red=True, fill=0.03),
    number("When the table had just six flavors, thirty percent bought.", "30%", "BOUGHT", "6 JAMS", fill=0.3, source="Iyengar & Lepper, 2000"),
    text("It's called choice overload. Too many options and your brain freezes.", ["choice", "overload.", "freezes."], female=True),
    stage("So cut your options down to three, and just pick one.", "PICK ONE", "reach", "start", px=640),
    outro("Follow if this explains your Netflix nights.", ["Netflix"]),
]),
"bystander_effect": ("Why nobody helps when everyone is watching 🧠", "bm_george", [
    intro("If you ever need help, don't count on a crowd.", ["crowd."]),
    stage("Someone falls on a busy street.", "EMERGENCY", "slump", None, fx=540),
    crowd("Everyone sees it. And everyone waits for someone else to act.", "EVERYONE WAITS", "someone else will help"),
    number("In a classic experiment, people who thought they were alone helped eighty five percent of the time.", "85%", "HELPED", "ALONE", fill=0.85),
    number("When they thought four others were there, only thirty one percent helped.", "31%", "HELPED", "IN A GROUP", red=True, fill=0.31, source="Darley & Latané, 1968"),
    text("It's called the bystander effect. The more people watching, the less each one feels responsible.", ["bystander", "effect.", "responsible."], female=True),
    stage("So if you need help, point at one person, and ask them directly.", "PICK ONE PERSON", "reach", None, ghost=True),
    outro("Follow. Share this with someone who needs to know it.", ["Share"]),
]),
"if_then_plans": ("The trick that makes you actually do it 🧠", "am_michael", [
    intro("Motivation isn't what makes you show up.", ["isn't"]),
    stage("You promise yourself you'll start working out.", "MOTIVATED", "cheer", "start", px=640),
    stage("A week later, you're back on the couch.", "THE COUCH", "sit", "couch"),
    crowd("Researchers split people who wanted to exercise into groups.", "THE STUDY", "same goal, different plan"),
    number("In the groups without a plan, only about a third exercised.", "~35%", "EXERCISED", "NO PLAN", fill=0.35),
    number("The group that wrote down exactly when and where they'd do it? Ninety one percent.", "91%", "EXERCISED", "A PLAN", red=True, fill=0.91, source="Milne, Orbell & Sheeran, 2002"),
    text("It's called an implementation intention. If it's seven a.m., then I put on my shoes.", ["implementation", "intention.", "then"], female=True),
    stage("So don't wait to feel like it. Decide when and where.", "WHEN + WHERE", "walk", "door", px=840),
    outro("Follow for more psychology that actually works.", ["works."]),
]),
"doorway_effect": ("Why you forget things when you walk into a room 🧠", "am_puck", [
    intro("You walked into the room, and forgot why.", ["forgot"]),
    stage("You get up to grab something.", "ON A MISSION", "walk", "door", px=840),
    stage("You walk through the door, and it's gone.", "GONE", "slump", "door", px=760),
    text("This isn't you getting old. Researchers found that walking through a doorway actually makes you forget more.", ["doorway"]),
    crowd("People were more likely to forget what they were carrying after passing through a door than after walking the same distance in one room.", "SAME DISTANCE", "one door makes the difference", source="Radvansky et al., 2011"),
    text("Your brain treats a doorway like the end of a scene. It files the old moment away.", ["end", "scene."], female=True),
    stage("So if you forget, walk back through the door. It often comes right back.", "GO BACK", "reach", "door", px=760),
    outro("Follow if this happens to you every day.", ["every"]),
]),
"pratfall_effect": ("Why mistakes make people like you more 🧠", "am_fenrir", [
    intro("Your mistakes might make people like you more.", ["more."]),
    stage("You try to look perfect all the time.", "PERFECT", "stand", None),
    text("In a classic experiment, people listened to a brilliant contestant answer quiz questions.", ["brilliant"]),
    stage("Then, at the end, he spilled coffee all over himself.", "OOPS", "slump", "desk"),
    text("And people liked him even more after the mistake.", ["more"]),
    text("It's called the pratfall effect. When someone competent slips up, they feel human.", ["pratfall", "effect.", "human."], female=True),
    stage("So stop hiding every flaw. Being real is what connects people.", "BE HUMAN", "cheer", None, source="Aronson, Willerman & Floyd, 1966"),
    outro("Follow for more psychology about people.", ["people."]),
]),
"lottery_happiness": ("Why winning the lottery won't fix your life 🧠", "bm_george", [
    intro("Even winning the lottery won't keep you happy.", ["happy."]),
    stage("You imagine that one big win changes everything.", "THE BIG WIN", "cheer", "start", px=640),
    text("Researchers compared lottery winners with ordinary people a while after they won.", ["lottery", "winners"]),
    text("The winners weren't much happier. And they enjoyed everyday pleasures less.", ["much", "less."]),
    crowd("Within months, most people go back to the same level of happiness they had before.", "BACK TO NORMAL", "the new becomes normal", source="Brickman, Coates & Janoff-Bulman, 1978"),
    text("It's called hedonic adaptation. Your brain gets used to anything, good or bad.", ["hedonic", "adaptation.", "anything,"], female=True),
    stage("So chase growth, not just things. Small wins every day beat one big moment.", "SMALL WINS", "walk", "stairs", px=700),
    outro("Follow for more psychology that changes how you think.", ["think."]),
]),
"peak_end_rule": ("Your brain only remembers two moments 🧠", "am_michael", [
    intro("Your brain only remembers two moments of everything.", ["two"]),
    stage("Think about your last vacation.", "VACATION", "stand", "bed", px=760),
    text("You don't remember every hour. You remember the best moment, and how it ended.", ["best", "ended."]),
    crowd("In a study, people held their hand in cold water. One trial was short. The other lasted longer, but ended slightly warmer.", "COLD WATER", "short vs long"),
    text("Most people chose to repeat the longer one. Because it ended better.", ["longer", "ended", "better."]),
    text("It's called the peak end rule. Your memory is a highlight reel, not a recording.", ["peak", "end", "rule.", "highlight"], female=True, ),
    stage("So end every day, every date, every project, on a high note.", "END STRONG", "cheer", "start", px=640, source="Kahneman et al., 1993"),
    outro("Follow for more psychology about your memory.", ["memory."]),
]),
"mere_exposure": ("Why you like things more the more you see them 🧠", "am_puck", [
    intro("You like things just because you've seen them before.", ["seen"]),
    stage("A song you hated starts growing on you.", "GROWING ON YOU", "stand", "phone", px=760),
    text("Psychologists showed people strange words and shapes, some once, some many times.", ["many", "times."]),
    text("People rated the ones they saw more often as more likable. Even though nothing else changed.", ["more", "likable."]),
    text("It's called the mere exposure effect. Familiar feels safe, and safe feels good.", ["mere", "exposure", "effect.", "safe"], female=True),
    crowd("That's why brands repeat the same ad again and again.", "AGAIN AND AGAIN", "familiar = trusted", source="Zajonc, 1968"),
    stage("So if you want people to trust you, just keep showing up.", "KEEP SHOWING UP", "walk", "door", px=840),
    outro("Follow, and keep showing up.", ["showing", "up."]),
]),
"ikea_effect": ("Why you love the things you build yourself 🧠", "am_fenrir", [
    intro("You overvalue anything you built yourself.", ["yourself."]),
    stage("You spend three hours building a wobbly shelf.", "BUILT IT", "reach", "desk"),
    stage("And somehow, it's your favorite piece of furniture.", "PROUD", "cheer", "desk"),
    text("In experiments, people who assembled simple furniture or folded origami valued it far more than people who didn't.", ["far", "more"]),
    text("They valued their own clumsy creations almost as much as ones made by experts.", ["experts."]),
    text("It's called the IKEA effect. Effort creates love.", ["IKEA", "effect.", "love."], female=True),
    stage("So if you want to care about something, build it with your own hands.", "BUILD IT", "walk", "stairs", px=700, source="Norton, Mochon & Ariely, 2012"),
    outro("Follow for more psychology you can use.", ["use."]),
]),
"phone_brain_drain": ("Your phone makes you dumber, even when it's off 🧠", "bm_george", [
    intro("Your phone drains your brain, even when it's off.", ["off."]),
    stage("You put your phone face down on the desk to focus.", "FOCUS MODE", "stand", "phone", px=760),
    crowd("Researchers tested hundreds of students on memory and attention.", "THE TEST", "phone in different places"),
    text("Some left their phone on the desk. Some in a pocket. Some in another room.", ["another", "room."]),
    text("The students whose phones were in another room did best. Even silent phones nearby lowered scores.", ["another", "room", "lowered"]),
    text("Part of your brain is always working not to check it.", ["always"], female=True),
    stage("So when you really need to focus, put the phone in another room.", "ANOTHER ROOM", "walk", "door", px=840, source="Ward et al., 2017"),
    outro("Follow, then put your phone away.", ["away."]),
]),
"fresh_start": ("Why Mondays feel like a new beginning 🧠", "am_michael", [
    intro("There's a reason you always start on Monday.", ["Monday."]),
    stage("I'll start on Monday.", "MONDAY", "stand", "calendar", px=760),
    text("Researchers looked at gym visits and found they jump at the start of a new week, a new month, and after birthdays.", ["new", "week,", "month,"]),
    text("These dates feel like a clean page. The old you belongs to the past.", ["clean", "page."]),
    text("It's called the fresh start effect.", ["fresh", "start", "effect."], female=True),
    stage("But here's the trick. You don't have to wait for Monday. Any moment can be a new start.", "START NOW", "walk", "start", px=640, source="Dai, Milkman & Riis, 2014"),
    stage("So pick today. Call it day one.", "DAY ONE", "cheer", None),
    outro("Follow if today is your day one.", ["day", "one."]),
]),
"five_to_one": ("The ratio that keeps relationships alive 🧠", "am_puck", [
    intro("One bad moment can cancel out a good one. Or five.", ["five."]),
    stage("You argue with someone you love.", "THE FIGHT", "stand", None, ghost=True, gpose="stand"),
    text("Psychologist John Gottman studied couples for decades.", ["decades."]),
    number("In stable relationships, there were about five positive moments for every negative one.", "5:1", "POSITIVE : NEGATIVE", "STABLE COUPLES", fill=0.83, source="Gottman, 1994"),
    text("Bad moments hit harder than good ones. So you need more good to balance them.", ["harder"], female=True),
    stage("So for every argument, add five small kind things. A smile. A thank you. A hug.", "5 FOR 1", "cheer", None, ghost=True, gpose="cheer"),
    outro("Follow, and send this to someone you love.", ["love."]),
]),
"dunning_kruger": ("Why the least skilled feel the most confident 🧠", "bm_george", [
    intro("The people who know the least feel the most sure.", ["least", "most"]),
    stage("Someone is completely sure they're right.", "100% SURE", "cheer", None),
    crowd("Researchers tested students on logic and grammar, then asked how well they thought they did.", "THE TEST", "how did you do?"),
    number("The lowest scorers actually scored around the twelfth percentile.", 12, "PERCENTILE", "REAL SCORE", red=True, fill=0.12),
    number("But they guessed they were around the sixty second.", 62, "PERCENTILE", "THEIR GUESS", fill=0.62, source="Kruger & Dunning, 1999"),
    text("It's called the Dunning Kruger effect. The skills you need to be good are the same skills you need to know you're bad.", ["Dunning", "Kruger", "effect."], female=True),
    stage("So if you feel totally sure, ask yourself what you might be missing.", "WHAT AM I MISSING", "reach", "desk"),
    outro("Follow for more psychology about thinking.", ["thinking."]),
]),
"anchoring": ("A random number can change your decision 🧠", "am_fenrir", [
    intro("A random number can control your decisions.", ["random"]),
    stage("You see a jacket marked down from five hundred to two hundred.", "SALE", "reach", "phone", px=760),
    text("In a famous study, people spun a wheel that landed on ten or sixty five. Then they guessed how many African countries were in the UN.", ["ten", "sixty", "five."]),
    number("People who got ten guessed about twenty five percent.", "25%", "THEIR GUESS", "AFTER 10", fill=0.25),
    number("People who got sixty five guessed about forty five percent.", "45%", "THEIR GUESS", "AFTER 65", red=True, fill=0.45, source="Tversky & Kahneman, 1974"),
    text("It's called anchoring. The first number you see quietly pulls every decision after it.", ["anchoring.", "first"], female=True),
    stage("So before you decide, ask: what number got into my head first?", "WHAT'S MY ANCHOR", "stand", "desk"),
    outro("Follow before your next big purchase.", ["purchase."]),
]),
"social_proof": ("Why you copy what everyone else does 🧠", "am_michael", [
    intro("You do what you see others doing. Even when you don't notice.", ["others"]),
    stage("You see a long line at a restaurant, and suddenly you want to eat there.", "THE LINE", "walk", "door", px=840),
    text("A hotel tested two cards asking guests to reuse their towels.", ["towels."]),
    number("The card about saving the environment got about thirty five percent.", "35%", "REUSED", "SAVE THE PLANET", fill=0.35),
    number("The card saying most guests reuse their towels got about forty four percent.", "44%", "REUSED", "MOST GUESTS DO", red=True, fill=0.44, source="Goldstein, Cialdini & Griskevicius, 2008"),
    text("It's called social proof. When you're unsure, you follow the crowd.", ["social", "proof.", "crowd."], female=True),
    stage("So choose who you spend time with. You'll become what they do.", "CHOOSE YOUR CROWD", "stand", None, ghost=True),
    outro("Follow, and surround yourself with better habits.", ["better"]),
]),
"endowment_effect": ("Why your stuff feels more valuable than it is 🧠", "am_puck", [
    intro("The moment you own something, it's worth more to you.", ["own"]),
    stage("You try to sell your old phone, and nobody wants to pay your price.", "MY PRICE", "reach", "phone", px=760),
    text("In a classic study, some students got a coffee mug. Others didn't.", ["coffee", "mug."]),
    number("Owners wouldn't sell for less than about seven dollars.", "$7", "TO SELL", "OWNERS", red=True, fill=0.7),
    number("Buyers would only pay about three.", "$3", "TO BUY", "BUYERS", fill=0.3, source="Kahneman, Knetsch & Thaler, 1990"),
    text("It's called the endowment effect. Owning something makes losing it feel painful.", ["endowment", "effect.", "painful."], female=True),
    stage("So before you keep something, ask: would I buy this today?", "WOULD I BUY IT", "stand", "desk"),
    outro("Follow for more psychology about money.", ["money."]),
]),
"loss_aversion": ("Why losing hurts twice as much as winning 🧠", "bm_george", [
    intro("Losing ten dollars hurts more than finding ten feels good.", ["hurts"]),
    stage("You find money on the street. Nice.", "FOUND IT", "cheer", None),
    stage("You lose the same amount. And it ruins your day.", "LOST IT", "slump", None),
    number("Research suggests losses feel about twice as strong as equal gains.", "2X", "STRONGER", "LOSSES", red=True, fill=0.66, source="Kahneman & Tversky, 1979"),
    text("It's called loss aversion. Your brain fights harder to avoid losing than to win.", ["loss", "aversion.", "losing"], female=True),
    text("That's why you stay in things that aren't working. Leaving feels like losing.", ["losing."]),
    stage("So ask yourself: am I staying because it's good, or because leaving feels like a loss?", "GOOD OR SCARED", "walk", "door", px=840),
    outro("Follow for more psychology about decisions.", ["decisions."]),
]),
"pygmalion": ("How other people's beliefs change your results 🧠", "am_fenrir", [
    intro("What others expect from you can change what you become.", ["expect"]),
    text("In a famous study, teachers were told some students were about to bloom.", ["bloom."]),
    text("The students were actually chosen at random.", ["random."]),
    crowd("By the end of the year, many of those students had improved more than their classmates.", "THE CHOSEN ONES", "picked at random", red_n=5, red_at=1.0, source="Rosenthal & Jacobson, 1968"),
    text("It's called the Pygmalion effect. When someone believes in you, they treat you differently, and you rise to it.", ["Pygmalion", "effect.", "rise"], female=True),
    stage("So expect great things from the people around you. And find people who expect them from you.", "BELIEVE", "cheer", None, ghost=True, gpose="cheer"),
    outro("Follow, and tag someone who believes in you.", ["believes"]),
]),
"ben_franklin": ("Ask someone for a favor to make them like you 🧠", "am_michael", [
    intro("Want someone to like you? Ask them for a favor.", ["favor."]),
    text("Benjamin Franklin had a rival who didn't like him.", ["rival"]),
    stage("So he asked to borrow a rare book from him.", "A FAVOR", "reach", "desk"),
    text("After that, the man became friendlier, and they stayed friends for life.", ["friends"]),
    text("Later, experiments found people liked someone more after doing them a favor.", ["more"]),
    text("It's called the Ben Franklin effect. Your brain thinks, I helped them, so I must like them.", ["Ben", "Franklin", "effect.", "like"], female=True),
    stage("So don't be afraid to ask. A small favor can build a real connection.", "JUST ASK", "walk", None, ghost=True, source="Jecker & Landy, 1969"),
    outro("Follow for more psychology about people.", ["people."]),
]),
"halo_effect": ("Why one good trait changes how people see you 🧠", "am_puck", [
    intro("One good thing about you changes everything people think.", ["everything"]),
    stage("Someone walks in looking confident and well dressed.", "FIRST IMPRESSION", "walk", "door", px=840),
    text("Instantly, people assume they're also smart, kind, and capable.", ["smart,", "kind,", "capable."]),
    text("Over a century ago, a psychologist noticed officers rated soldiers who looked good as better at everything else too.", ["everything"]),
    text("It's called the halo effect. One bright trait lights up the whole picture.", ["halo", "effect.", "whole"], female=True),
    stage("So take care of how you show up. First impressions spread.", "SHOW UP", "cheer", None, source="Thorndike, 1920"),
    outro("Follow for more psychology about first impressions.", ["first"]),
]),
"multitasking": ("Multitasking is making you worse at everything 🧠", "bm_george", [
    intro("You're not good at multitasking. Nobody is.", ["Nobody"]),
    stage("Music on. Phone buzzing. Three tabs open.", "MULTITASKING", "stand", "phone", px=760),
    text("Stanford researchers compared heavy multitaskers with light ones.", ["heavy"]),
    text("The heavy multitaskers were actually worse at ignoring distractions and switching between tasks.", ["worse"]),
    text("Every switch costs your brain a little time and focus.", ["switch"], female=True),
    stage("So do one thing at a time. Finish it. Then move on.", "ONE THING", "walk", "desk", px=740, source="Ophir, Nass & Wagner, 2009"),
    outro("Follow, then close a few tabs.", ["tabs."]),
]),
"present_bias": ("Why future you always gets stuck with the work 🧠", "am_fenrir", [
    intro("You keep leaving your problems to future you.", ["future"]),
    stage("Tonight, you stay up late. Future you can deal with being tired.", "LATER", "sit", "couch"),
    stage("And future you is always exhausted.", "FUTURE YOU", "slump", "bed", px=760),
    text("Brain scans suggest people think about their future selves a bit like strangers.", ["strangers."]),
    text("So it's easy to make them pay for what you want now.", ["now."]),
    text("It's called present bias. Now always feels more important than later.", ["present", "bias."], female=True),
    stage("So do one small favor for future you today. They'll thank you.", "HELP FUTURE YOU", "reach", None, ghost=True, source="Hershfield et al., 2009"),
    outro("Follow for more psychology about habits.", ["habits."]),
]),
"habit_time": ("How long it really takes to build a habit 🧠", "am_michael", [
    intro("Twenty one days to build a habit? That's a myth.", ["myth."]),
    stage("You try a new habit for three weeks, and it still feels hard.", "DAY 21", "slump", "calendar", px=760, label="21"),
    text("Researchers followed people building new daily habits, like drinking water or going for a walk.", ["daily", "habits,"]),
    number("On average, it took about sixty six days for the habit to become automatic.", 66, "DAYS", "REALITY", red=True, fill=0.66, source="Lally et al., 2010"),
    text("And missing one day didn't ruin it.", ["didn't"], female=True),
    stage("So if it still feels hard, you're not failing. You're in the middle.", "KEEP GOING", "walk", "stairs", px=700),
    outro("Follow if you're on day one.", ["day", "one."]),
]),
}

for key, (title, voice, scenes) in BANK.items():
    json.dump({"id": key, "title": title, "voice": voice, "speed": 1.05, "scenes": scenes},
              open(f"scripts/{key}.json", "w"), indent=1)
print(len(BANK), "scripts written")
