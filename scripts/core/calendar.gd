class_name Calendar
## The year: four seasons of fourteen days, from the first of autumn to the last
## of summer, and what the sky does on each of them.

const DAYS_PER_SEASON := 14
const LAST_DAY := DAYS_PER_SEASON * 4
const SEASONS := ["Autumn", "Winter", "Spring", "Summer"]
const MORNING := 6.0
const MIDNIGHT := 24.0

const TITLES := [
	"The Deer Who Takes Pears", "Is Someone There?", "Rain, With Apologies", "Two Syllables", "Things My Mother Planted", "Bread Weather", "Letters in the Mud",
	"A Good Day for Soup", "Everybody Has a Theory", "Red Is a Kind of Loud", "Three Short Flashes", "The Well", "It Was Instinct", "The Lantern Supper",
	"First Snow, No Sun", "Dark Means No", "Have You Left?", "Soup Again", "Forwarded by the Moon", "A Cough Goes Round", "The Long Table",
	"The Deep Cave", "Snow on the Sundial", "Practising Foxes", "A Fox the Size of a Thumb", "Nobody Is Cold on Purpose", "The Ice Says Something", "The Long Beam",
	"Mud, Triumphant", "The Frog Question", "Seven Questions from Nobody", "How Warm Bread Smells", "Umbrella Weather", "That Was Not an Answer", "The Committee Convenes",
	"Maya Sits Down", "The Healer's Apprentice", "A Spring Nobody Mentioned", "Maya Stands Up", "Two Cups", "The Sound of Everything Drinking", "Blossom Night",
	"Berry Tea", "Not Gold", "Not a Horse Either", "A Name Everyone Remembers", "The Shape of a House", "The Mirror Shook", "Too Hot to Guess",
	"Thunder, Mostly Talk", "The Moon, the Stars, the Sea", "The Whole Sky", "The Sun", "How to Carry It", "What a Healer Does", "The Longest Night",
]

## sun, cloud (sun between clouds), grey, rain, storm (from the afternoon on), snow,
## moon (a grey day and a clear night). Vima needs sun or moon to speak.
const SKY := [
	"sun", "sun", "rain", "sun", "sun", "cloud", "sun", "rain", "cloud", "sun", "storm", "sun", "sun", "cloud",
	"snow", "grey", "grey", "snow", "moon", "grey", "snow", "sun", "snow", "grey", "sun", "snow", "grey", "sun",
	"sun", "rain", "sun", "cloud", "rain", "sun", "sun", "rain", "grey", "sun", "cloud", "sun", "rain", "sun",
	"sun", "sun", "cloud", "rain", "sun", "sun", "sun", "storm", "sun", "cloud", "sun", "sun", "sun", "sun",
]
const SKY_WORDS := {"sun": "Sun", "cloud": "Sun and clouds", "grey": "Grey", "rain": "Rain", "storm": "Storm", "snow": "Snow", "moon": "Grey, clear by night"}


## 0 autumn, 1 winter, 2 spring, 3 summer. Day 1 is the first day of the game.
static func season(day: int) -> int:
	return clampi((day - 1) / DAYS_PER_SEASON, 0, 3)


static func season_name(day: int) -> String:
	return SEASONS[season(day)]


static func day_of_season(day: int) -> int:
	return (day - 1) % DAYS_PER_SEASON + 1


static func day_number(season_id: int, day_in_season: int) -> int:
	return season_id * DAYS_PER_SEASON + day_in_season


static func title(day: int) -> String:
	return TITLES[clampi(day - 1, 0, TITLES.size() - 1)]


## Where we are on the year line, 0..4, for shaders and light.
static func year_line(day: int, clock: float) -> float:
	return clampf((day - 1 + clock / 24.0) / DAYS_PER_SEASON, 0.0, 3.999)


static func sky(day: int) -> String:
	return SKY[clampi(day - 1, 0, SKY.size() - 1)]


## How closed the lid of clouds is, 0..1.
static func lid(weather: String, clock: float) -> float:
	match weather:
		"cloud": return 0.22
		"grey": return 0.95
		"rain": return 1.0
		"snow": return 0.88
		"storm": return clampf((clock - 13.5) / 2.5, 0.0, 1.0)
		"moon": return 0.95 * (1.0 - smoothstep(17.5, 19.0, clock))
	return 0.0


static func is_wet(weather: String, clock: float) -> bool:
	return weather == "rain" or (weather == "storm" and clock > 16.0)


## Snow on the ground: comes with the first of winter, goes with the thaw.
static func snow_cover(day: int, clock: float) -> float:
	var t := day + clock / 24.0
	var from := float(day_number(1, 1)) + 0.25
	var to := float(day_number(1, DAYS_PER_SEASON)) + 0.4
	return clampf(smoothstep(from, from + 1.2, t) * (1.0 - smoothstep(to, to + 1.3, t)), 0.0, 1.0)


static func clock_text(clock: float) -> String:
	var minutes := int(clock * 60.0) / 10 * 10
	return "%d:%02d" % [minutes / 60 % 24, minutes % 60]


static func part_of_day(clock: float) -> String:
	if clock < 5.0 or clock >= 21.5:
		return "night"
	if clock < 11.0:
		return "morning"
	if clock < 17.0:
		return "day"
	return "evening"
