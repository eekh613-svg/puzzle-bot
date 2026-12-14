"""Topic bank: each topic has its own opening and its own combination of visuals (no fixed template).
Run `python make_scripts.py` after editing."""
import json, os, glob

os.makedirs("scripts", exist_ok=True)
for f in glob.glob("scripts/*.json"): os.remove(f)
F = dict(voice="af_heart", reverb=True)


def intro(kind, say, red=()): return {"type": "intro", "intro": kind, "say": say, "red": list(red), **F}
def slam(say, red=()): return {"type": "slam", "say": say, "red": list(red)}
def text(say, red=(), female=False): return {"type": "text", "say": say, "red": list(red), **(F if female else {})}
def stage(say, word, pose="stand", prop=None, **kw): return {"type": "stage", "say": say, "word": word, "pose": pose, **({"prop": prop} if prop else {}), **kw}
def S(kind, say, **kw): return {"type": kind, "say": say, **kw}


BANK = {
"planning_fallacy": ("Why you never finish on time 🧠", "am_michael", [
    intro("cubes", "Here's why you're always late, even when you plan.", ["late"]),
    S("hourglass", "You make a plan. You give yourself plenty of time.", word="PLENTY OF TIME"),
    slam("And somehow, you still run out.", ["out."]),
    S("split", "Students were asked how long their thesis would take. They guessed about thirty four days. It took fifty five.",
      word="THESIS", left={"title": "THEIR GUESS", "value": "34", "note": "days"}, right={"title": "REALITY", "value": "55", "note": "days"},
      source="Buehler, Griffin & Ross, 1994"),
    text("It's called the planning fallacy. Your brain plans for the perfect day, not the real one.", ["planning", "fallacy.", "real"], True),
    S("particles", "So next time you make a plan, double it.", form="X2"),
]),
"spotlight_effect": ("You think everyone noticed. They didn't 🧠", "am_michael", [
    intro("tunnel", "You think everyone is watching you. They're not.", ["watching"]),
    S("eye", "You walk into a room, and you feel every eye on you.", word="ALL EYES ON ME", title_at="bottom"),
    S("split", "Students wore an embarrassing T-shirt into a room. They guessed half the people noticed. Only about a quarter did.",
      word="THE SHIRT", left={"title": "THEY GUESSED", "value": "50%"}, right={"title": "ACTUALLY", "value": "25%"},
      source="Gilovich, Medvec & Savitsky, 2000"),
    text("It's called the spotlight effect. Everyone else is too busy thinking about themselves.", ["spotlight", "effect.", "themselves."], True),
    S("particles", "So go ahead. Nobody is keeping score.", form="FREE"),
]),
"choice_overload": ("Why more choices make you choose nothing 🧠", "am_fenrir", [
    intro("city", "More options can make you do nothing at all.", ["nothing"]),
    S("jars", "A grocery store set up a tasting table with twenty four flavors of jam.", n=24, pick=-1, word="24 FLAVORS", title_at="bottom"),
    S("bars", "Only three percent of those shoppers bought a jar. With just six flavors, thirty percent bought.",
      word="WHO BOUGHT", bars=[["24 jams", 3, "3%"], ["6 jams", 30, "30%"]], hi=1, source="Iyengar & Lepper, 2000"),
    slam("Too many options and your brain freezes.", ["freezes."]),
    text("It's called choice overload.", ["choice", "overload."], True),
    S("jars", "So cut it down to three, and just pick one.", n=3, pick=1, word="PICK ONE", title_at="bottom"),
]),
"bystander_effect": ("Why nobody helps when everyone is watching 🧠", "bm_george", [
    intro("ring", "If you ever need help, don't count on a crowd.", ["crowd."]),
    S("network", "Someone falls on a busy street. Everyone sees it, and everyone waits for someone else.", word="EVERYONE WAITS", spread=False),
    S("split", "People who thought they were alone helped eighty five percent of the time. With four others around, thirty one percent.",
      word="WHO HELPED", left={"title": "ALONE", "value": "85%"}, right={"title": "IN A GROUP", "value": "31%"}, source="Darley & Latané, 1968"),
    text("It's called the bystander effect. The more people watching, the less each one feels responsible.", ["bystander", "effect.", "responsible."], True),
    stage("So if you need help, point at one person and ask them directly.", "PICK ONE PERSON", "reach", None, ghost=True),
]),
"if_then_plans": ("The trick that makes you actually do it 🧠", "am_michael", [
    intro("cubes", "Motivation isn't what makes you show up.", ["isn't"]),
    stage("You promise yourself you'll start working out. A week later, you're back on the couch.", "THE COUCH", "sit", "couch"),
    S("bars", "Without a plan, only about a third exercised. People who wrote down exactly when and where? Ninety one percent.",
      word="WHO SHOWED UP", bars=[["no plan", 35, "~35%"], ["a plan", 91, "91%"]], hi=1, source="Milne, Orbell & Sheeran, 2002"),
    slam("If it's seven a.m., then I put on my shoes.", ["If", "then"]),
    text("It's called an implementation intention. Decide when and where, before you need motivation.", ["implementation", "intention.", "when", "where,"], True),
    S("timeline", "Pick the moment, the place, and the first tiny step.", events=[["the time", "7:00"], ["the place", "GYM"], ["first step", "SHOES"]], word="THE PLAN"),
]),
"doorway_effect": ("Why you forget things when you walk into a room 🧠", "am_puck", [
    intro("tunnel", "You walked into the room, and forgot why.", ["forgot"]),
    stage("You get up to grab something. You walk through the door, and it's gone.", "GONE", "walk", "door", px=840),
    S("maze", "Researchers found that walking through a doorway makes people forget more than walking the same distance in one room.",
      word="ONE DOOR", source="Radvansky et al., 2011"),
    text("Your brain treats a doorway like the end of a scene, and files the old moment away.", ["end", "scene,"], True),
    slam("So walk back through the door. It often comes right back.", ["back"]),
]),
"pratfall_effect": ("Why mistakes make people like you more 🧠", "am_fenrir", [
    intro("city", "Your mistakes might make people like you more.", ["more."]),
    slam("You try to look perfect all the time.", ["perfect"]),
    stage("In an experiment, a brilliant quiz contestant spilled coffee all over himself.", "OOPS", "slump", "desk"),
    S("scale", "And people liked him even more after the mistake.", left="PERFECT", right="HUMAN", tilt=13, word="LIKED MORE",
      source="Aronson, Willerman & Floyd, 1966"),
    text("It's called the pratfall effect. When someone competent slips up, they feel human.", ["pratfall", "effect.", "human."], True),
    S("particles", "So stop hiding every flaw.", form="BE REAL"),
]),
"lottery_happiness": ("Why winning the lottery won't fix your life 🧠", "bm_george", [
    intro("ring", "Even winning the lottery won't keep you happy.", ["happy."]),
    S("wheel", "You imagine one big win changes everything.", word="THE BIG WIN", values=["WIN", "$", "WIN", "$", "WIN", "$", "WIN", "$"], land=0),
    S("curve", "Lottery winners get a spike of joy. Then they drift back to where they were before.",
      word="HAPPINESS", points=[0.4, 0.42, 0.95, 0.7, 0.5, 0.43, 0.42], marks=[[0.32, "the win"], [0.9, "back to normal"]],
      xlabel="time", ylabel="happiness", source="Brickman, Coates & Janoff-Bulman, 1978"),
    text("It's called hedonic adaptation. Your brain gets used to anything.", ["hedonic", "adaptation.", "anything."], True),
    S("stairs", "So chase small wins every day. They keep lifting you.", word="SMALL WINS", steps=["TODAY", "+1", "+1", "+1", "+1"]),
]),
"peak_end_rule": ("Your brain only remembers two moments 🧠", "am_michael", [
    intro("tunnel", "Your brain only remembers two moments of everything.", ["two"]),
    S("thermo", "People held a hand in cold water. One trial was short. The other was longer, but ended slightly warmer.",
      word="COLD WATER", **{"from": 0.25, "to": 0.4}),
    S("curve", "Most chose to repeat the longer one, because it ended better.", word="THE MEMORY",
      points=[0.3, 0.6, 0.9, 0.6, 0.35], marks=[[0.45, "the peak"], [0.97, "the end"]], xlabel="time", ylabel="intensity",
      source="Kahneman et al., 1993"),
    text("It's called the peak end rule. Your memory is a highlight reel.", ["peak", "end", "rule.", "highlight"], True),
    S("particles", "So end every day on a high note.", form="END HIGH"),
]),
"mere_exposure": ("Why you like things more the more you see them 🧠", "am_puck", [
    intro("cubes", "You like things just because you've seen them before.", ["seen"]),
    S("phone", "A song you hated starts growing on you.", word="ON REPEAT",
      msgs=["Now playing", "Now playing", "Now playing", "Now playing", "Now playing", "Now playing"], mult=1),
    S("bars", "People rated strange words and shapes as more likable the more times they had seen them.",
      word="LIKING", bars=[["seen 1x", 2, ""], ["seen 5x", 4, ""], ["seen 25x", 7, ""]], hi=2, source="Zajonc, 1968"),
    text("It's called the mere exposure effect. Familiar feels safe, and safe feels good.", ["mere", "exposure", "safe"], True),
    S("network", "So if you want people to trust you, keep showing up.", word="KEEP SHOWING UP"),
]),
"ikea_effect": ("Why you love the things you build yourself 🧠", "am_fenrir", [
    intro("city", "You overvalue anything you built yourself.", ["yourself."]),
    stage("You spend three hours building a wobbly shelf, and it becomes your favorite thing.", "BUILT IT", "reach", "desk"),
    S("scale", "People valued their own clumsy creations almost as much as ones made by experts.", left="EXPERT", right="MINE", tilt=6,
      word="ALMOST EQUAL", source="Norton, Mochon & Ariely, 2012"),
    text("It's called the IKEA effect. Effort creates love.", ["IKEA", "effect.", "love."], True),
    S("stairs", "So build the things you want to care about.", word="BUILD IT", steps=["IDEA", "TRY", "FIX", "BUILD", "LOVE"]),
]),
"phone_brain_drain": ("Your phone makes you dumber, even when it's off 🧠", "bm_george", [
    intro("tunnel", "Your phone drains your brain, even when it's off.", ["off."]),
    S("phone", "You flip your phone face down to focus. But part of you is still with it.", word="FOCUS?"),
    S("bars", "Students who left their phone in another room did best on memory tests. Phones on the desk did worst.",
      word="TEST SCORES", bars=[["on desk", 4, ""], ["in pocket", 5, ""], ["other room", 7, ""]], hi=2, source="Ward et al., 2017"),
    text("Part of your brain is always working not to check it.", ["always"], True),
    stage("So when you really need to focus, put it in another room.", "ANOTHER ROOM", "walk", "door", px=840),
]),
"fresh_start": ("Why Mondays feel like a new beginning 🧠", "am_michael", [
    intro("ring", "There's a reason you always start on Monday.", ["Monday."]),
    S("timeline", "Gym visits jump at the start of a new week, a new month, and after birthdays.",
      events=[["a new week", "MON"], ["a new month", "1st"], ["a birthday", "B-DAY"]], word="FRESH STARTS",
      source="Dai, Milkman & Riis, 2014"),
    text("It's called the fresh start effect. New dates feel like a clean page.", ["fresh", "start", "clean"], True),
    S("dominoes", "But you don't need Monday. One small push today starts the whole chain.", word="START TODAY"),
    S("particles", "Call today day one.", form="DAY 1"),
]),
"five_to_one": ("The ratio that keeps relationships alive 🧠", "am_puck", [
    intro("cubes", "One bad moment can cancel out a good one. Or five.", ["five."]),
    S("scale", "Bad moments weigh more than good ones.", left="GOOD", right="BAD", tilt=15, word="HEAVIER"),
    S("tokens", "Psychologist John Gottman found stable couples had about five positive moments for every negative one.",
      left=1, right=5, llabel="NEGATIVE", rlabel="POSITIVE", word="5 TO 1", source="Gottman, 1994"),
    text("You need more good to balance the bad.", ["more", "good"], True),
    slam("A smile. A thank you. A hug. Five for one.", ["Five"]),
]),
"dunning_kruger": ("Why the least skilled feel the most confident 🧠", "bm_george", [
    intro("city", "The people who know the least feel the most sure.", ["least", "most"]),
    S("curve", "Confidence shoots up when you know a little. Then it crashes when you learn more.", word="CONFIDENCE",
      points=[0.1, 0.95, 0.35, 0.25, 0.5, 0.75], marks=[[0.2, "I know it all"], [0.6, "oh no"]], xlabel="knowledge", ylabel="confidence"),
    S("split", "The lowest scorers on a logic test were around the twelfth percentile, but guessed the sixty second.",
      word="THE TEST", left={"title": "REAL SCORE", "value": "12th"}, right={"title": "THEIR GUESS", "value": "62nd"}, source="Kruger & Dunning, 1999"),
    text("It's called the Dunning Kruger effect.", ["Dunning", "Kruger"], True),
    S("maze", "So if you feel totally sure, ask what you might be missing.", word="WHAT AM I MISSING", seed=7),
]),
"anchoring": ("A random number can change your decision 🧠", "am_fenrir", [
    intro("tunnel", "A random number can control your decisions.", ["random"]),
    S("wheel", "People spun a wheel that landed on ten or sixty five. Then they guessed how many African countries were in the UN.",
      word="SPIN", land=1),
    S("split", "Those who got ten guessed about twenty five percent. Those who got sixty five guessed about forty five.",
      word="THEIR GUESS", left={"title": "AFTER 10", "value": "25%"}, right={"title": "AFTER 65", "value": "45%"}, source="Tversky & Kahneman, 1974"),
    text("It's called anchoring. The first number you see pulls every decision after it.", ["anchoring.", "first"], True),
    slam("Before you buy, ask what number got into your head first.", ["first."]),
]),
"social_proof": ("Why you copy what everyone else does 🧠", "am_michael", [
    intro("ring", "You do what you see others doing.", ["others"]),
    S("network", "When one person starts, everyone around them follows.", word="IT SPREADS"),
    S("bars", "A hotel card about the environment got thirty five percent of guests to reuse towels. A card saying most guests do it? Forty four.",
      word="TOWELS REUSED", bars=[["save the planet", 35, "35%"], ["most guests do", 44, "44%"]], hi=1,
      source="Goldstein, Cialdini & Griskevicius, 2008"),
    text("It's called social proof. When you're unsure, you follow the crowd.", ["social", "proof.", "crowd."], True),
    stage("So choose who you spend time with. You'll become what they do.", "CHOOSE YOUR CROWD", "stand", None, ghost=True),
]),
"endowment_effect": ("Why your stuff feels more valuable than it is 🧠", "am_puck", [
    intro("cubes", "The moment you own something, it's worth more to you.", ["own"]),
    S("split", "Students given a coffee mug wouldn't sell it for less than about seven dollars. Buyers would only pay about three.",
      word="SAME MUG", left={"title": "BUYERS PAY", "value": "$3"}, right={"title": "OWNERS ASK", "value": "$7"},
      source="Kahneman, Knetsch & Thaler, 1990"),
    S("scale", "Owning it makes losing it feel heavier.", left="THEIRS", right="MINE", tilt=14, word="MINE WEIGHS MORE"),
    text("It's called the endowment effect.", ["endowment", "effect."], True),
    slam("Before you keep something, ask: would I buy this today?", ["today?"]),
]),
"loss_aversion": ("Why losing hurts twice as much as winning 🧠", "bm_george", [
    intro("city", "Losing ten dollars hurts more than finding ten feels good.", ["hurts"]),
    S("scale", "Losses feel about twice as strong as equal gains.", left="WIN $10", right="LOSE $10", tilt=16, word="2X HEAVIER",
      source="Kahneman & Tversky, 1979"),
    text("It's called loss aversion. Your brain fights harder not to lose than to win.", ["loss", "aversion.", "lose"], True),
    S("hourglass", "That's why you stay in things that aren't working. Leaving feels like losing.", word="STAYING"),
    stage("Ask yourself: am I staying because it's good, or because leaving feels like a loss?", "GOOD OR SCARED", "walk", "door", px=840),
]),
"pygmalion": ("How other people's beliefs change your results 🧠", "am_fenrir", [
    intro("tunnel", "What others expect from you can change what you become.", ["expect"]),
    {"type": "crowd", "say": "Teachers were told some students were about to bloom. They were actually picked at random.",
     "word": "PICKED AT RANDOM", "red_n": 5, "red_at": 1.0},
    S("curve", "By the end of the year, many of those students had improved more than their classmates.",
      word="RESULTS", points=[0.2, 0.3, 0.45, 0.65, 0.85], marks=[[0.95, "expected to bloom"]], xlabel="school year", ylabel="progress",
      source="Rosenthal & Jacobson, 1968"),
    text("It's called the Pygmalion effect. When someone believes in you, you rise to it.", ["Pygmalion", "rise"], True),
    S("network", "So expect great things from the people around you.", word="BELIEVE"),
]),
"ben_franklin": ("Ask someone for a favor to make them like you 🧠", "am_michael", [
    intro("ring", "Want someone to like you? Ask them for a favor.", ["favor."]),
    slam("Benjamin Franklin had a rival who didn't like him.", ["rival"]),
    stage("So he asked to borrow a rare book from him. They became friends for life.", "A FAVOR", "reach", "desk"),
    text("Your brain thinks: I helped them, so I must like them.", ["like"], True),
    S("network", "A small favor can build a real connection.", word="JUST ASK", source="Jecker & Landy, 1969"),
]),
"halo_effect": ("Why one good trait changes how people see you 🧠", "am_puck", [
    intro("cubes", "One good thing about you changes everything people think.", ["everything"]),
    S("eye", "Someone walks in looking confident and well dressed.", word="FIRST LOOK", title_at="bottom"),
    slam("Instantly they seem smart, kind, and capable.", ["smart,", "kind,", "capable."]),
    text("It's called the halo effect. One bright trait lights up the whole picture.", ["halo", "effect.", "whole"], True),
    S("particles", "So take care of how you show up.", form="SHOW UP", source="Thorndike, 1920"),
]),
"multitasking": ("Multitasking is making you worse at everything 🧠", "bm_george", [
    intro("city", "You're not good at multitasking. Nobody is.", ["Nobody"]),
    S("phone", "Music on. Phone buzzing. Three tabs open.", word="ALL AT ONCE"),
    S("hourglass", "Heavy multitaskers were actually worse at ignoring distractions and switching tasks. Every switch costs you time.",
      word="SWITCH COST", source="Ophir, Nass & Wagner, 2009"),
    text("Your brain doesn't multitask. It just switches, over and over.", ["switches,"], True),
    S("particles", "So do one thing at a time.", form="1 THING"),
]),
"present_bias": ("Why future you always gets stuck with the work 🧠", "am_fenrir", [
    intro("tunnel", "You keep leaving your problems to future you.", ["future"]),
    S("split", "Tonight you stay up late. Tomorrow you pay for it.", word="THE DEAL",
      left={"title": "NOW", "value": "FUN"}, right={"title": "LATER", "value": "TIRED"}),
    text("Brain scans suggest people think about their future selves a bit like strangers.", ["strangers."]),
    text("It's called present bias. Now always feels more important than later.", ["present", "bias."], True),
    S("stairs", "So do one small favor for future you today.", word="HELP FUTURE YOU", steps=["TODAY", "TOMORROW", "NEXT WEEK", "NEXT YEAR", "YOU"],
      source="Ersner-Hershfield et al., 2009"),
]),
"habit_time": ("How long it really takes to build a habit 🧠", "am_michael", [
    intro("ring", "Twenty one days to build a habit? That's a myth.", ["myth."]),
    S("stairs", "People building new daily habits took about sixty six days on average before it became automatic.",
      word="66 DAYS", steps=["DAY 1", "DAY 21", "DAY 40", "DAY 55", "DAY 66"], source="Lally et al., 2010"),
    S("dominoes", "And missing one day didn't ruin it. The chain keeps going.", word="KEEP GOING", all_fall=True),
    text("If it still feels hard, you're not failing. You're in the middle.", ["middle."], True),
    S("particles", "Keep going.", form="DAY 22"),
]),
}

for key, (title, voice, scenes) in BANK.items():
    json.dump({"id": key, "title": title, "voice": voice, "speed": 1.05, "scenes": scenes},
              open(f"scripts/{key}.json", "w"), indent=1)
print(len(BANK), "scripts written")
