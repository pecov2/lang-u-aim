"""単語ごとのレベル(試験の単語帳用)とテーマ(テーマ別単語帳用)。

レベルは CEFR のおおよその目安で、公式の単語リストではない。
  1: A1(入門)  2: A2(初級)  3: B1(中級)  4: B2(中上級)  5: C1(上級)
None はどの試験の単語帳にも入れない単語(テーマ別の単語帳にだけ入る)。
"""

THEME_NAMES = {
    "an": "動物", "pl": "植物・自然", "wx": "天気・空・季節", "tm": "時間・数・順番",
    "fd": "食べ物・飲み物", "bd": "体・健康", "pp": "人・家族・仕事", "hm": "家・くらしの道具",
    "cl": "服・身につけるもの", "sc": "学校・勉強", "tr": "乗り物", "pc": "町・建物・場所",
    "sp": "スポーツ・遊び", "ar": "音楽・芸術・趣味", "fa": "ファンタジー・物語",
    "ab": "ことば・気持ち・考え", "ps": "位置・方向", "vb": "動き・することば", "ad": "ようす・感じ",
}

_T = {
"an": """dog cat bird fish horse cow pig rabbit animal bear monkey elephant lion duck frog tiger snake mouse sheep chicken bee
butterfly whale turtle owl deer fox panda penguin shark ant goat squirrel kangaroo dolphin octopus crab camel parrot eagle swan
bat wolf zebra giraffe koala jellyfish snail feather shell hamster peacock flamingo seal polar-bear dinosaur worm hedgehog beaver
raccoon gorilla hippo rhino ostrich puppy kitten ladybug spider mosquito donkey lamb beetle caterpillar goldfish pigeon seagull
lizard otter crocodile rooster cub moth dragonfly firefly grasshopper seahorse starfish pelican llama chick duckling piglet pony
mole hawk toad walrus crow hummingbird chipmunk reindeer cheetah toucan stork sloth lobster squid oyster puffin cocoon calf robin
sparrow woodpecker porcupine moose eel clam shrimp tadpole orca chameleon goose turkey bull hyena meerkat sea-urchin foal fawn joey
gosling hump mane tusk hoof claw paw beak fin antler horn whisker tail trunk fang pouch tentacle snout nest web flock swarm hive
skunk armadillo platypus bison yak alpaca lynx leopard gazelle warthog baboon lemur orangutan chimpanzee anteater wombat opossum
badger weasel ferret vulture heron kingfisher canary cockatoo emu albatross stingray swordfish piranha catfish salmon tuna sardine
mussel scallop barnacle coral anemone iguana gecko salamander cobra scorpion centipede termite cricket cicada flea wasp bumblebee
slug mantis footprint coop""",
"pl": """tree flower river mountain sea forest lake island beach leaf grass stone hill sand field cave waterfall desert volcano pond
puddle branch seed earth valley ocean iceberg mud cactus sunflower acorn pebble rock orchard meadow stream jungle oasis glacier
canyon riverbank bamboo vine log stump twig thorn petal root swamp dune boulder tide ivy fern tulip daisy lotus dandelion clover
pine-cone geyser hedge moss reed lily orchid whirlpool lagoon pasture gravel plant cliff dust""",
"wx": """weather sky rain snow sun moon star wind cloud rainbow ice storm sunrise sunset shadow smoke lightning thunder planet comet
icicle hail fog spring summer autumn winter season""",
"tm": """time day night morning week year month hour minute weekend birthday holiday future calendar zero one two three four five six
seven eight nine ten eleven twelve twenty hundred thousand first second third last next half o'clock noon afternoon evening number""",
"fd": """apple food water bread egg milk rice meat fruit vegetable tea coffee cake chocolate breakfast lunch dinner sugar salt soup
sandwich ice-cream juice banana potato cheese carrot onion strawberry grape peach cookie pizza noodles honey butter salad popcorn
lemon watermelon corn mushroom pancake curry sushi jam cereal pie pepper garlic cabbage pumpkin cherry pineapple beans toast yogurt
candy dessert steak dumpling muffin peanut olive spinach broccoli lettuce cucumber tomato avocado sausage bacon waffle donut pear
coconut lollipop plum mango melon blueberry omelet spaghetti hamburger pretzel porridge lemonade pea eggplant radish chestnut
cupcake pudding ketchup cotton-candy smoothie cracker croissant bagel kiwi apricot raisin pickle stew ice-cube marshmallow ginger
lime papaya celery zucchini asparagus almond walnut brownie flour dough fries popsicle chips gum jelly tangerine grapefruit
raspberry beet turnip taco hot-dog meatball seaweed tofu cheesecake pomegranate blackberry mint syrup burrito ramen milkshake cocoa
leek lychee pistachio cranberry artichoke gravy gummy-bear scone kale guava cashew toffee passion-fruit orange rice-ball""",
"bd": """hand eye head face mouth ear nose hair foot arm tooth body finger knee neck voice shoulder stomach heart cheek lip thumb
beard elbow tongue toe forehead chest eyebrow wrist ankle chin heel fist lap belly waist eyelash palm wrinkle freckle jaw throat
fingernail ponytail braid skin bone muscle dimple mustache leg health bandage thermometer stethoscope wheelchair crutch""",
"pp": """friend family teacher child baby boy girl man woman brother sister mother father son daughter doctor student neighbor
police-officer grandmother grandfather uncle nurse farmer aunt cousin wife husband chef firefighter pilot artist dentist waiter
king queen princess twin guest customer driver singer scientist baker captain actor author hero passenger visitor nephew niece
magician clown astronaut mechanic librarian photographer dancer sailor carpenter plumber gardener cashier tourist champion toddler
pianist referee lifeguard mail-carrier florist vet shepherd juggler acrobat conductor barber tailor fisherman beekeeper goalkeeper
hiker swimmer skier surfer bride audience crowd babysitter diver climber skater runner winner coach cowboy ballerina lumberjack
painter zookeeper electrician hairdresser detective judge pharmacist ringmaster people parent police member classmate""",
"hm": """house room door window table chair bag key umbrella kitchen bathroom bed garden box cup bottle desk wall floor clock sofa
mirror soap lamp towel knife fork spoon plate wallet button candle pillow toothbrush scissors ladder bucket blanket curtain shelf
drawer fridge trash stairs balcony carpet vase bowl kettle pan bell rope ribbon tissue battery hammer nail tape glue needle broom
sponge basket jar tray chimney gate mailbox doorbell ceiling cushion hammock bench rake mop bathtub oven microwave toaster closet
attic hanger alarm-clock shower doorknob light-switch rug stool cupboard bunk-bed laundry teapot faucet doormat dishwasher
washing-machine fireplace bookshelf quilt lid jug hallway porch garage mattress vacuum-cleaner remote-control plug trash-can dustpan
toolbox screwdriver wrench padlock chain tape-measure pillowcase blender napkin tablecloth picture-frame wallpaper air-conditioner
socket mug doorstep chandelier rocking-chair nightstand laundry-basket ironing-board clothespin coat-rack wardrobe highchair
armchair ladle spatula rolling-pin grater colander thermos lunchbox toothpaste hairbrush lipstick pliers saw hose sprinkler
lawnmower pitchfork birdhouse doghouse saddle horseshoe skylight shutter placemat peeler cooler picnic-basket egg-carton
rubber-band parcel folding-fan perfume nail-polish tweezers feather-duster leash coaster wrapping-paper recycling-bin screw knot
hook net shed well glass bedroom living-room bath cradle rattle fire flag parasol compass magnet flashlight telescope microscope binoculars anchor lantern hourglass
piggy-bank globe wheelbarrow watering-can magnifying-glass phone computer camera map pocket coin""",
"cl": """shoe hat clothes glasses shirt coat sock glove scarf necklace belt boots pajamas backpack sleeve zipper helmet mask apron
sunglasses raincoat slippers vest overalls mittens earmuffs sneakers sandals bow-tie bathrobe cardigan hoodie beret headband wig
tank-top leggings beanie bandana hairpin locket wristband tights visor brooch cap dress sweater uniform suitcase passport snorkel
goggles wetsuit flippers costume""",
"sc": """school book word pen letter question homework test eraser ruler notebook pencil classroom paper envelope stamp newspaper
magazine dictionary page math science history English art language class sticker bookmark crayon chalk stapler paintbrush
blackboard paperclip thumbtack sharpener calculator abacus whiteboard quill list message address email internet news television
library""",
"tr": """car train bus bike plane ticket taxi ship truck boat rocket elevator sled skateboard tricycle stroller scooter unicycle
hot-air-balloon submarine canoe kayak raft tractor bulldozer dump-truck fire-truck ambulance police-car tow-truck garbage-truck
motorcycle helicopter ferry tugboat yacht tram cable-car sleigh carriage snowmobile rickshaw jet-ski chariot glider speedboat
parachute lifebuoy paddle blimp""",
"pc": """city country station shop park hospital street bridge airport hotel restaurant office bank market world museum zoo
post-office supermarket village road corner roof fence farm stadium factory temple tower castle gym pool theater bakery pharmacy
playground bus-stop port tunnel statue fountain traffic-light crosswalk lighthouse cafe bookstore aquarium barn cabin skyscraper
windmill igloo treehouse greenhouse pier haystack scarecrow canal alley billboard gas-station streetlight vineyard gazebo tepee silo
dam roundabout signpost buoy building town convenience-store amusement-park cafeteria""",
"sp": """ball game toy doll kite balloon puzzle race prize tent seesaw yo-yo dice marble jump-rope trampoline frisbee
domino dart pinwheel snow-globe rubber-duck hopscotch leapfrog pogo-stick sparkler firecracker confetti party-hat ferris-wheel
roller-coaster merry-go-round kaleidoscope puppet tightrope trapeze stilts surfboard fishing-rod campfire snowman sandcastle
baseball basketball soccer tennis volleyball sport team club festival party gift hobby""",
"ar": """music movie picture song guitar piano drum violin trumpet flute harmonica music-box cymbal cello harp saxophone tuba gong
maracas banjo bagpipes metronome easel palette film""",
"fa": """crown robot mermaid wizard unicorn dragon fairy elf genie treasure-chest treasure-map sword shield cannon catapult
drawbridge moat throne tiara jester cauldron broomstick crystal-ball cape skeleton mummy witch gravestone ogre troll scepter goblet
potion haunted-house armor pirate knight sundial weathervane secret""",
"ab": """money name job color idea problem story dream plan trip future life air size sign noise sound price hello sorry
welcome health group card""",
"ps": """on in under behind between near above below across along around into through left up down upstairs downstairs abroad
upward downward forward backward sideways ahead apart away back inside outside everywhere somewhere nowhere nearby overhead
underwater upside-down inside-out""",
}

THEME = {}
for _t, _ws in _T.items():
    for _w in _ws.split():
        THEME.setdefault(_w.replace("-", " ") if _w not in ("yo-yo", "merry-go-round", "high-five", "blow-dry", "brand-new", "half-empty",
                                                               "worn-out", "polka-dotted", "hot-air-balloon") else _w, _t)
# ハイフンを含むキー
for _w in ("yo-yo", "merry-go-round"):
    THEME[_w] = "sp"
THEME["hot-air balloon"] = "tr"
THEME.pop("hot-air-balloon", None)


# ---- レベル ----
_L = {
1: """apple book car dog cat house water friend family school teacher money time day night morning food city country room door window
table chair bag shoe hand eye head child name job train station shop river mountain flower weather word eat drink go come see listen
speak read write buy sell open close walk run sleep swim sing cook wait help learn teach give take make know think live big small hot
cold new old good bad happy sad easy difficult fast slow long short high cheap expensive beautiful busy hungry tired young kind always
often today tomorrow yesterday bread egg milk rice fish meat fruit vegetable tea coffee bird tree sea sky rain snow sun moon star park
hospital doctor bus bike plane ticket phone computer picture letter music movie game ball hat clothes key umbrella week birthday play
watch study work call use find like love sit stand jump fly ride dance draw laugh cry breakfast lunch dinner kitchen bathroom bed
garden street animal horse cow pig rabbit baby boy girl man woman brother sister mother father son daughter pen cake face mouth ear
nose hair foot arm body spring summer autumn winter year month hour color number question song shirt cup box desk wall floor cloud
want say put get help red blue green yellow white black pink purple brown here there now soon together very sunny rainy cloudy
on in under one two three four five six seven eight nine ten eleven twelve twenty hundred first second third o'clock noon afternoon
evening hello sorry welcome baseball basketball soccer tennis volleyball sport team club math science English art class classmate
page people television cap dress sweater card glass bath bedroom living room town orange far up down left tea juice banana potato
cheese ice cream bear monkey elephant lion duck frog zoo doll piano guitar""",
2: """understand answer ask smile throw catch push pull cut break fix build grow hold bring pay wake wear climb fall hug shout smell
taste try remember believe change arrive leave soft hard wet dry thick thin wide narrow deep famous popular dangerous safe free rich
poor lucky sour spicy cute again already still maybe quickly slowly before after also tooth hour idea problem story coat bottle fire
wind leaf grass stone gift holiday party need hope enjoy tell show turn keep borrow lend return rest practice check explain decide
feel hear look worry thank invite join win count kick move same different important right wrong true special bored excited surprised
afraid nervous careful healthy fresh ready perfect round loud lonely almost only really too enough outside inside everywhere someday
finally light heavy dark bright dirty full empty quiet noisy strong weak tall sick warm cool sweet delicious interesting angry sleepy
never sometimes usually early late breakfast kitchen bridge airport hotel restaurant library office bank market beach island lake
forest glasses chocolate finger knee neck voice dream plan trip weekend season minute future map newspaper magazine camera clock
calendar toy sofa mirror student soap neighbor lamp sugar salt soup sandwich police officer pick drop hide share paint pour bake plant
feed cross follow save spend order wrap tie fold knock ring shine blow melt float shake point wave whisper stay hurry relax thirsty
shy brave proud funny smart lazy polite strange square sharp crowded comfortable colorful messy favorite awake alone broken later
once twice probably suddenly carefully abroad upstairs tonight ago shoulder stomach heart hill sand rainbow ice storm world museum
post office supermarket village road corner roof fence elevator towel knife fork spoon plate pocket wallet button candle balloon kite
tent grandmother grandfather uncle nurse farmer pillow aunt cousin wife husband chef firefighter pilot artist dentist waiter carrot
onion strawberry grape peach cookie pizza noodles honey butter tiger snake mouse sheep chicken bee butterfly whale turtle owl
zero last next half sweater uniform group dictionary email internet news building festival hobby health life air leg rice ball sign
happen hurt pass between behind near above below across along around into through thousand member parent police history language
convenience store amusement park cafeteria desk homework test eraser ruler notebook pencil salad lemon taxi ship truck boat passport
suitcase pencil sunrise sunset field paper envelope stamp sock glove scarf toothbrush scissors ladder bucket wild modern ancient calm
serious rude jealous wooden striped golden fluffy straight curly asleep windy snowy gentle honest friendly low flat tiny huge boring
exciting scary useful simple wonderful yet ever nearby away back downstairs rarely recently loudly quietly lift dig roll bite boil mix
peel fill spill sweep lock hang pack swing skate ski sneeze yawn nod breathe agree promise wish guess cheer celebrate repeat collect
deliver chase fight sew iron fry slice chew swallow hit touch bow clap jog stretch dive surf camp hike rent earn cost print copy type
search charge recycle waste protect forgive sticky smooth crispy juicy raw ripe frozen salty bitter even quite anytime forever ahead
upside down immediately definitely exactly luckily""",
}
for _n in (1, 2):
    _L[_n] = _L[_n].replace("police officer", "police_officer").replace("ice cream", "ice_cream").replace("post office", "post_office") \
        .replace("rice ball", "rice_ball").replace("living room", "living_room").replace("upside down", "upside_down") \
        .replace("convenience store", "convenience_store").replace("amusement park", "amusement_park")

# 3〜5 は名詞を中心に明示し、動詞・形容詞・副詞はリストにないものを追加順で振り分ける
_L[3] = """cheek lip thumb beard blanket curtain shelf drawer fridge trash homework sunrise sunset field cave waterfall salad popcorn corn
mushroom deer fox panda penguin shark ant passport flag elbow tongue toe stairs balcony carpet vase bowl kettle pan castle tower temple
factory farm stadium desert volcano pond branch seed pancake curry pie pepper goat squirrel kangaroo dolphin octopus crab camel robot
rocket coin crown gym pool theater bakery pharmacy playground bus stop port tunnel classroom bell rope ribbon necklace belt boots
pajamas backpack tissue battery garlic cabbage pumpkin cherry pineapple beans toast yogurt candy dessert parrot eagle swan bat wolf
zebra giraffe king queen princess twin guest customer driver singer scientist baker hammer nail tape glue needle broom sponge basket
jar tray earth planet shadow smoke lightning thunder mud dust shell feather puzzle secret prize race noise sound message address list
price captain actor author hero passenger visitor nephew niece forehead chest gate statue fountain traffic light crosswalk lighthouse
valley ocean steak peanut olive lettuce dinosaur tomato bench helmet mask apron sunglasses raincoat slippers cafe bookstore aquarium
cliff compass telescope microscope magnet flashlight drum violin trumpet flute tourist champion shower closet garage oven microwave
crowd audience coach winner runner skin bone muscle jungle bride throat wrist ankle chin
sport team hobby uniform""".replace("bus stop", "bus_stop").replace("traffic light", "traffic_light")
_L[4] = """oasis glacier canyon iceberg footprint jaw fingernail eyebrow ceiling chimney faucet fireplace mattress laundry sleeve zipper
cushion hammock telescope parachute anchor lantern hourglass globe wheelbarrow binoculars cabin barn skyscraper windmill greenhouse
pier orchard meadow stream comet cactus pebble boulder swamp dune hail fog tide hedge vine root thorn petal lifeguard referee
carpenter plumber gardener cashier mechanic librarian photographer astronaut electrician detective judge pharmacist conductor
tailor barber fisherman babysitter vet florist shepherd ambulance helicopter motorcycle ferry tram tractor submarine canoe yacht
wheelchair crutch thermometer bandage stethoscope perfume calculator billboard gas station recycling bin dam well signpost
roundabout gravel coral salmon tuna sardine leopard bison chimpanzee vulture scorpion termite cricket wasp flock swarm hive nest
web tail horn beak fin trunk fang pouch claw paw hoof mane hump antler tusk sword shield armor cannon throne skeleton witch
sundial costume potion festival cafeteria""".replace("gas station", "gas_station").replace("recycling bin", "recycling_bin")
_L[5] = """tentacle snout whisker coop leash alley canal lagoon pasture vineyard reed moss scepter goblet catapult drawbridge moat jester
cauldron gravestone weathervane chariot glider tugboat"""

# 試験の単語帳には入れない(動物の鳴き声・子ども向けの言い回し・見た目の感じを表す幼い語など)
NONE = set("""moo neigh quack baa cluck squeak oink purr hiss howl wag peck honk hoot beep tick creak chirp buzz roar squawk
high-five cartwheel curtsy hand-in-hand blow-dry toasty glittery sparkly squishy gooey lumpy floppy pointy zigzag polka-dotted
flowery feathery scaly buttery cheesy fruity minty soapy grassy sugary woolly crumbly mossy thorny leafless spooky fizzy foamy puffy
bushy leafy steamy shady crunchy yo-yo waddle slither flutter dangle snuggle sunbathe scramble unplug doodle scribble slurp munch
pout drool gargle floss shampoo tuck squishy stretchy bouncy scratchy silky prickly toothless hairy sunburned rummage huddle cuddle
dunk twirl lace soapy cloudless chipped scratched patched plaid hoarse heavily evenly side-by-side salute hoist trim curl dye pin
roll-over lie-down squat trudge swoop pant growl slam rustle blindfolded playfully shyly wildly joyfully thirstily gobble beckon
drizzle half-empty worn-out moldy stale sulky seasick gnaw nuzzle pounce prowl scurry teeter rear snip lather wriggle trot freckled
rosy scruffy grimy overripe unripe lukewarm steaming gusty sleek greedily messily fidget smirk gape boo molt tuck-in towel-off
goofy nosy peppery slushy dewy tanned cuddly preen coil squawk sizzle twinkle swat squash wring frizzy lopsided speckled teary
knotted busily sleepily noisily lazily hungrily loosely smoothly barefoot sleeveless homemade triangular oval wobbly glowing smoky
flick click scroll label stomp squint blush hiccup nudge perch hover tug skid zoom pump beg poke fan dented cracked spotless
overflowing drenched cluttered faded slimy fuzzy""".split())
NONE = {w.replace("-", " ") for w in NONE}
NONE |= {"yo-yo", "high-five", "blow-dry", "polka-dotted", "half-empty", "worn-out"}

LEVEL = {}
for _n in (5, 4, 3, 2, 1):   # 低いレベルを後に入れて優先する
    for _w in _L[_n].split():
        LEVEL[_w.replace("_", " ")] = _n


def level_of(key, pos, idx):
    """idx は英語データでの並び順(0始まり)。"""
    if key in LEVEL:
        return LEVEL[key]
    if key in NONE:
        return None
    if pos in ("v", "a", "d"):
        if idx < 700:
            return 3
        if idx < 1400:
            return 4
        return 5
    return None


def theme_of(key, pos):
    if key in THEME:
        return THEME[key]
    if pos == "v":
        return "vb"
    if pos in ("a", "d"):
        return "ad"
    return "ab"


# ---- 25回目(アカデミック語)の追加 ----
THEME_NAMES["ss"] = "科学・社会"
_ADD_THEME = {
    "ss": """experiment laboratory research theory evidence data chart survey sample conclusion fossil species mammal ecosystem habitat
predator prey camouflage population photosynthesis bacteria cell molecule oxygen climate temperature atmosphere drought flood erosion
earthquake lava continent orbit gravity satellite mineral crystal layer surface cycle electricity fuel pollution agriculture reservoir""",
    "sc": "statistics lecture professor campus scholarship semester graduation deadline essay",
    "pp": "industry economy profit income employee budget",
}
for _c, _ws in _ADD_THEME.items():
    for _w in _ws.split():
        THEME[_w] = _c
_ADD_LV = {
    3: """experiment laboratory research data chart survey sample professor campus graduation deadline essay fossil mammal temperature
climate flood earthquake electricity fuel pollution oxygen continent satellite gravity lava cell bacteria industry employee budget income
profit economy population surface increase decrease observe predict examine survive export transport rare solid liquid tropical rural
coastal""",
    4: """theory evidence statistics conclusion lecture scholarship semester species ecosystem habitat predator prey drought erosion
atmosphere orbit mineral crystal layer cycle reservoir agriculture molecule analyze estimate investigate summarize classify evolve adapt
pollinate erupt vibrate reflect absorb evaporate dissolve manufacture expand urban arctic dense abundant vertical accurate renewable
toxic fertile""",
    5: "photosynthesis camouflage",
}
for _n, _ws in _ADD_LV.items():
    for _w in _ws.split():
        LEVEL.setdefault(_w, _n)


# ---- 2501〜5000語(26回目〜)の追加: data/words/src/b5k/lvNN.txt(キー|レベル|テーマ)----
import glob as _glob, os as _os
for _fn in sorted(_glob.glob(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data", "words", "src", "b5k", "lv*.txt"))):
    for _ln in open(_fn, encoding="utf-8"):
        _p = _ln.rstrip("\n").split("|")
        if len(_p) != 3:
            continue
        THEME[_p[0]] = _p[2]
        if _p[1] == "-":
            NONE.add(_p[0])
        else:
            LEVEL[_p[0]] = int(_p[1])
