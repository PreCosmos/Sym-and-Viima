class_name Screens
extends CanvasLayer
## Everything that opens over the valley: the satchel, the songbook, shops, the
## workbench, the board in the square, and the menu.

signal closed

var world: World
var _open: Control
var _picked := -1                        # a pocket somebody is carrying things from
var _page := "today"


func _ready() -> void:
	layer = 12


func is_open() -> bool:
	return _open != null


## A sheet of paper in the middle of the screen. Returns the box to fill.
func sheet(title: String, size := Vector2(1080, 680), subtitle := "") -> VBoxContainer:
	if _open:
		_shut(false)
	_open = Control.new()
	_open.set_anchors_preset(Control.PRESET_FULL_RECT)
	_open.theme = Look.theme()
	add_child(_open)
	var dim := ColorRect.new()
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.13, 0.07, 0.14, 0.42)
	_open.add_child(dim)
	var p := PanelContainer.new()
	var s := Look.paper(30, 4, 34)
	s.content_margin_top = 24
	p.add_theme_stylebox_override("panel", s)
	p.custom_minimum_size = size
	p.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_BOTH
	_open.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	p.add_child(v)
	var head := HBoxContainer.new()
	v.add_child(head)
	var t := VBoxContainer.new()
	t.add_theme_constant_override("separation", -6)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.add_child(Look.words(title, 44, "title"))
	if subtitle != "":
		t.add_child(Look.words(subtitle, 23, "italic", Look.INK_SOFT))
	head.add_child(t)
	var x := Button.new()
	x.text = "Close   %s" % Keys.label("menu")
	x.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	x.pressed.connect(shut)
	head.add_child(x)
	dim.modulate.a = 0.0
	p.modulate.a = 0.0
	var tw := _open.create_tween().set_parallel()
	tw.tween_property(dim, "modulate:a", 1.0, 0.15)
	tw.tween_property(p, "modulate:a", 1.0, 0.15)
	if world:
		world.cam.hands_off = true
		world.hud.offer([])
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Sound.play("paper", -4.0)
	return v


func shut() -> void:
	_shut(true)


func _shut(for_good: bool) -> void:
	if _open == null:
		return
	_open.queue_free()
	_open = null
	_picked = -1
	if for_good:
		if world:
			world.cam.hands_off = false
			if world.awake:
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		Sound.play("page", -8.0)
		closed.emit()


func _unhandled_input(e: InputEvent) -> void:
	if _open == null or _open.has_meta("stay"):
		return
	if e.is_action_pressed("menu") or e.is_action_pressed("satchel") or (e.is_action_pressed("songbook")):
		get_viewport().set_input_as_handled()
		shut()


# --- the satchel ------------------------------------------------------------------------

func satchel() -> void:
	var v := sheet("Satchel", Vector2(1080, 600), "Held together by habit.")
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 30)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(row)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 14)
	row.add_child(left)
	var info := VBoxContainer.new()
	info.custom_minimum_size = Vector2(300, 0)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var slots: Array[Hud.Slot] = []
	for part: Array in [["On the belt", 0, 10], ["In the bag", 10, Game.POCKETS]]:
		left.add_child(Look.words(part[0], 22, "bold", Look.INK_SOFT))
		var g := GridContainer.new()
		g.columns = 10
		g.add_theme_constant_override("h_separation", 6)
		g.add_theme_constant_override("v_separation", 6)
		left.add_child(g)
		for i in range(part[1], part[2]):
			var s := Hud.Slot.new()
			s.custom_minimum_size = Vector2(60, 60)
			s.key = str((i + 1) % 10) if i < 10 else ""
			s.put(Game.bag[i])
			s.mouse_filter = Control.MOUSE_FILTER_STOP
			s.mouse_entered.connect(func() -> void: _describe(info, Game.bag[i].id if Game.bag[i] != null else ""))
			s.gui_input.connect(func(e: InputEvent) -> void:
				if e is InputEventMouseButton and e.pressed:
					if e.button_index == MOUSE_BUTTON_LEFT:
						if _picked < 0:
							if Game.bag[i] != null:
								_picked = i
						else:
							Game.swap(_picked, i)
							_picked = -1
						for k in slots.size():
							slots[k].put(Game.bag[k])
							slots[k].chosen = k == _picked
						Sound.play("tick", -8.0)
					elif e.button_index == MOUSE_BUTTON_RIGHT and Game.bag[i] != null and Items.meal(Game.bag[i].id) > 0:
						if Game.eat(Game.bag[i].id):
							Sound.play("eat")
							slots[i].put(Game.bag[i]))
			g.add_child(s)
			slots.append(s)
	left.add_child(Look.words("Click to move things.  Right-click to eat.", 20, "italic", Look.INK_SOFT))
	row.add_child(info)
	_describe(info, Game.held())


func _describe(box: VBoxContainer, id: String) -> void:
	for c in box.get_children():
		box.remove_child(c)
		c.queue_free()
	if id == "":
		return
	box.add_theme_constant_override("separation", 6)
	var pic := Look.picture(Items.icon(id), 150)
	box.add_child(pic)
	box.add_child(Look.words(Items.called(id), 32, "title"))
	var l := Look.words(Items.text(id), 23, "italic", Look.INK_SOFT)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 280
	box.add_child(l)
	var facts := []
	if Items.meal(id) > 0:
		facts.append("Eating it gives %d strength." % Items.meal(id))
	if Items.price(id) > 0:
		facts.append("Kass pays %d." % Items.price(id))
	if Items.kind(id) == "seed":
		var c: Dictionary = Items.CROPS[Items.ALL[id].crop]
		facts.append("Grows in %s, ready in %d days." % [" and ".join(c.seasons.map(func(s: int) -> String: return Calendar.SEASONS[s].to_lower())), c.days])
	for f: String in facts:
		var t := Look.words(f, 21, "body")
		t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		t.custom_minimum_size.x = 280
		box.add_child(t)


# --- lists of things ------------------------------------------------------------------------

func _scroll(v: Container, tall := 470.0) -> VBoxContainer:
	var s := ScrollContainer.new()
	s.custom_minimum_size.y = tall
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 8)
	s.add_child(list)
	return list


## One thing on a shelf: picture, name, a line about it, and a button.
func _shelf(list: VBoxContainer, id: String, words: String, button: String, can: bool, act: Callable, extra: Control = null) -> Button:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.flat(Look.PAPER_DARK, 16, 8))
	list.add_child(p)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	p.add_child(row)
	row.add_child(Look.picture(Items.icon(id), 62))
	var t := VBoxContainer.new()
	t.add_theme_constant_override("separation", -3)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(t)
	t.add_child(Look.words(Items.called(id), 25, "bold"))
	var l := Look.words(words, 20, "italic", Look.INK_SOFT)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.add_child(l)
	if extra:
		row.add_child(extra)
	var b := Button.new()
	b.text = button
	b.disabled = not can
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.custom_minimum_size.x = 120
	b.pressed.connect(act)
	var on := Look.flat(Look.SUN_PALE, 14, 10)
	b.add_theme_stylebox_override("normal", on)
	row.add_child(b)
	return b


func _purse() -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_child(Look.picture(load("res://assets/icons/ui/coin.png"), 32))
	h.add_child(Look.words(str(Game.money), 28, "bold"))
	return h


func trade(who: String) -> void:
	_trade(who, "buy")


func _trade(who: String, tab: String) -> void:
	var shop: Dictionary = Shops.ALL[who]
	var v := sheet(shop.title, Vector2(960, 700), shop.words)
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 10)
	v.add_child(bar)
	if who == "kass":
		for t: Array in [["buy", "Buy"], ["sell", "Sell"]]:
			var b := Button.new()
			b.text = t[1]
			b.toggle_mode = true
			b.button_pressed = tab == t[0]
			b.pressed.connect(_trade.bind(who, t[0]))
			bar.add_child(b)
	var pad := Control.new()
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(pad)
	bar.add_child(_purse())
	var list := _scroll(v)
	if tab == "buy":
		for id: String in Shops.goods(who, Game.season()):
			var words := Items.text(id)
			if Items.kind(id) == "seed":
				words = "%s Ready in %d days." % [words, Items.CROPS[Items.ALL[id].crop].days]
			_shelf(list, id, words, "%d coins" % Items.cost(id), Game.money >= Items.cost(id) and Game.has_room(id), func() -> void:
				var n := 5 if Input.is_key_pressed(KEY_SHIFT) else 1
				for _i in n:
					if Game.has_room(id) and Game.pay(Items.cost(id)):
						Game.give(id, 1, true)
						Game.count_up("bought", 1)
				Sound.play("coins")
				_trade(who, tab))
		v.add_child(Look.words("Hold Shift to buy five.", 20, "italic", Look.INK_SOFT))
	else:
		var any := false
		for id: String in _have():
			if Items.price(id) <= 0:
				continue
			any = true
			_shelf(list, id, "You have %d." % Game.count(id), "%d coins" % Items.price(id), true, func() -> void:
				var n := mini(Game.count(id), 10 if Input.is_key_pressed(KEY_SHIFT) else 1)
				if Game.take(id, n):
					Game.earn(Items.price(id) * n)
					Game.count_up("earned", Items.price(id) * n)
				Sound.play("coins")
				_trade(who, tab))
		if not any:
			list.add_child(Look.words("You have nothing he would call merchandise.", 24, "italic", Look.INK_SOFT))
		v.add_child(Look.words("Hold Shift to sell ten.", 20, "italic", Look.INK_SOFT))


static func _have() -> Array:
	var out := []
	for p: Variant in Game.bag:
		if p != null and not p.id in out:
			out.append(p.id)
	return out


func _needs(needs: Dictionary) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	for k: String in needs:
		var c := HBoxContainer.new()
		c.add_theme_constant_override("separation", 2)
		c.tooltip_text = Items.called(k)
		var pic := Look.picture(Items.icon(k), 38)
		pic.tooltip_text = Items.called(k)
		pic.mouse_filter = Control.MOUSE_FILTER_PASS
		c.add_child(pic)
		var enough: bool = Game.count(k) >= needs[k]
		c.add_child(Look.words("%d/%d" % [Game.count(k), needs[k]], 21, "bold", Look.INK if enough else Look.BRICK))
		h.add_child(c)
	h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return h


func bench() -> void:
	var v := sheet("The workbench", Vector2(1040, 720), "Your father lets you use everything except the small chisel.")
	var list := _scroll(v)
	var pieces := Shops.pieces()
	pieces.sort_custom(func(a: String, b: String) -> bool: return int(Game.can_afford_parts(Items.ALL[a].needs)) > int(Game.can_afford_parts(Items.ALL[b].needs)))
	for id: String in pieces:
		var needs: Dictionary = Items.ALL[id].needs
		_shelf(list, id, Items.text(id), "Make", Game.can_afford_parts(needs), func() -> void:
			if Game.make(id, needs):
				Sound.play("craft")
			bench(), _needs(needs))


func brew() -> void:
	var v := sheet("Maya's table", Vector2(960, 560), "Label everything. Taste nothing twice.")
	var list := _scroll(v, 340)
	for id: String in Items.REMEDIES:
		var needs: Dictionary = Items.REMEDIES[id]
		_shelf(list, id, Items.text(id), "Brew", Game.can_afford_parts(needs), func() -> void:
			if Game.make(id, needs):
				Sound.play("brew")
				Game.count_up("brewed", 1)
			brew(), _needs(needs))


func crate() -> void:
	var v := sheet("The crate", Vector2(960, 700), "Whatever is in here tonight, Kass pays for in the morning.")
	var sum := 0
	for id: String in Game.crate:
		sum += Items.price(id) * int(Game.crate[id])
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	v.add_child(top)
	top.add_child(Look.words("In the crate:", 24, "bold"))
	for id: String in Game.crate:
		var b := Button.new()
		b.icon = Items.icon(id)
		b.expand_icon = true
		b.custom_minimum_size = Vector2(110, 52)
		b.text = "x%d" % Game.crate[id]
		b.tooltip_text = "Take back: " + Items.called(id)
		b.pressed.connect(func() -> void:
			if Game.give(id, 1, true):
				Game.crate[id] -= 1
				if Game.crate[id] <= 0:
					Game.crate.erase(id)
			crate())
		top.add_child(b)
	if Game.crate.is_empty():
		top.add_child(Look.words("air, and a spider with a good attitude", 23, "italic", Look.INK_SOFT))
	else:
		top.add_child(Look.words("= %d coins tomorrow" % sum, 24, "bold", Look.TEAL))
	var list := _scroll(v)
	for id: String in _have():
		if Items.price(id) <= 0:
			continue
		_shelf(list, id, "You have %d. Worth %d each." % [Game.count(id), Items.price(id)], "Put in", true, func() -> void:
			var n := Game.count(id) if Input.is_key_pressed(KEY_SHIFT) else 1
			if Game.take(id, n):
				Game.crate[id] = int(Game.crate.get(id, 0)) + n
			Sound.play("place", -6.0)
			crate())
	v.add_child(Look.words("Hold Shift to put in all of one kind.", 20, "italic", Look.INK_SOFT))


func board() -> void:
	var v := sheet("The board", Vector2(1080, 700), "Notes, requests, and one lost mitten since the year before last.")
	var ids := Errands.on_board(Game.day, Game.errands)
	var flow := GridContainer.new()
	flow.columns = 3
	flow.add_theme_constant_override("h_separation", 18)
	flow.add_theme_constant_override("v_separation", 18)
	var list := _scroll(v, 520)
	list.add_child(flow)
	if ids.is_empty():
		list.add_child(Look.words("Nothing today. The mitten remains hopeful.", 26, "italic", Look.INK_SOFT))
	for id: String in ids:
		var e: Dictionary = Errands.ALL[id]
		var p := PanelContainer.new()
		var tone: Color = [Color("fff6d8"), Color("f6e6cf"), Color("e9eed8"), Color("f4dfd8")][hash(id) % 4]
		p.add_theme_stylebox_override("panel", Look.paper(8, 2, 18, tone, Color(People.ALL[e.who].ink as String)))
		p.custom_minimum_size = Vector2(318, 230)
		flow.add_child(p)
		var c := VBoxContainer.new()
		p.add_child(c)
		var l := Look.words(e.note, 27, "hand", Color(People.ALL[e.who].ink as String))
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 280
		l.size_flags_vertical = Control.SIZE_EXPAND_FILL
		c.add_child(l)
		c.add_child(_needs(e.needs))
		var b := Button.new()
		b.text = "Hand it over  (%d coins)" % e.pay
		b.disabled = not Errands.is_ready(id)
		b.pressed.connect(func() -> void:
			Errands.finish(id)
			Sound.play("coins")
			_thanks(id))
		c.add_child(b)


func _thanks(id: String) -> void:
	var e: Dictionary = Errands.ALL[id]
	shut()
	world.hud.tell("%s: %s" % [People.called(e.who), e.thanks])
	world.hud.tell("+%d" % e.pay, load("res://assets/icons/ui/coin.png"))


# --- the songbook ----------------------------------------------------------------------------

const PAGES := [["today", "Today"], ["her", "Her"], ["quests", "Favours"], ["people", "People"], ["wild", "Neighbours"], ["song", "The song"], ["pictures", "Pictures"]]


func songbook(page := "") -> void:
	if page != "":
		_page = page
	var v := sheet("Songbook", Vector2(1180, 740), "Private. (Everybody knows.)")
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 8)
	v.add_child(bar)
	for p: Array in PAGES:
		if p[0] == "her" and not Game.flag("met_vima"):
			continue
		var b := Button.new()
		b.text = p[1]
		b.toggle_mode = true
		b.button_pressed = p[0] == _page
		b.pressed.connect(songbook.bind(p[0]))
		bar.add_child(b)
	match _page:
		"today": _page_today(v)
		"her": _page_her(v)
		"quests": _page_quests(v)
		"people": _page_people(v)
		"wild": _page_wild(v)
		"song": _page_song(v)
		"pictures": _page_pictures(v)


func _para(list: Container, text: String, size := 25, kind := "body", tone := Look.INK) -> Label:
	var l := Look.words(text, size, kind, tone)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_child(l)
	return l


func _page_today(v: VBoxContainer) -> void:
	var list := _scroll(v)
	_para(list, "%s, day %d of %s" % [Calendar.title(Game.day), Calendar.day_of_season(Game.day), Calendar.season_name(Game.day)], 34, "title")
	_para(list, "Sky: %s." % Calendar.SKY_WORDS[Game.sky()].to_lower(), 23, "italic", Look.INK_SOFT)
	for g: String in world.story.goals():
		_para(list, "·  " + g, 30, "hand")
	if not Quests.running().is_empty():
		_para(list, "·  %s asked for something. (See Favours.)" % Items.together(Quests.running().map(func(id: String) -> String: return People.called(Quests.ALL[id].who))), 27, "hand")
	var ids := Errands.on_board(Game.day, Game.errands)
	if not ids.is_empty():
		_para(list, "On the board in the square", 26, "bold")
		for id: String in ids:
			var needs := []
			for k: String in Errands.ALL[id].needs:
				needs.append("%d of %d %s" % [Game.count(k), Errands.ALL[id].needs[k], Items.noun(k, Errands.ALL[id].needs[k])])
			_para(list, "·  %s: %s (until the %s)" % [People.called(Errands.ALL[id].who), ", ".join(needs), _until(Errands.ALL[id].to)], 27, "hand")
	_para(list, "The valley is %s." % Neighbours.life_word(Game.life()).to_lower(), 24, "italic", Look.INK_SOFT)


static func _until(day: int) -> String:
	return "%s day of %s" % [World.ordinal(Calendar.day_of_season(day)), Calendar.season_name(day).to_lower()]


func _page_her(v: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 30)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(row)
	var left := _scroll(row)
	_para(left, "What I know about %s" % ("her" if Game.flag("knows_name") else "whoever is there"), 32, "title")
	if Game.facts.is_empty():
		_para(left, "She is there. (Is that one thing or everything?)", 28, "hand")
	for f: String in Game.facts:
		_para(left, "·  " + f, 28, "hand")
	var right := VBoxContainer.new()
	right.custom_minimum_size.x = 390
	row.add_child(right)
	right.add_child(Look.words("How she talks", 28, "title"))
	for k: Array in [["yes", "yes"], ["no", "no (or a cloud)"], ["again", "say that again"], ["laugh", "laughing"], ["confused", "what?"], ["danger", "danger"]]:
		var h := HBoxContainer.new()
		var dark := PanelContainer.new()
		dark.add_theme_stylebox_override("panel", Look.flat(Color("3b2c48"), 12, 4))
		var pic := Look.picture(load("res://assets/icons/ui/light_%s.png" % k[0]), 40)
		pic.custom_minimum_size = Vector2(96, 44)
		dark.add_child(pic)
		h.add_child(dark)
		h.add_child(Look.gap(8))
		h.add_child(Look.words(k[1], 27, "hand"))
		right.add_child(h)


## What people have asked for, how it goes on, and a button that lights the way.
func _page_quests(v: VBoxContainer) -> void:
	var all := Quests.running()
	var done := Quests.done()
	v.add_child(Look.words("Small things for other people. %d of %d done. There is no hurry." % [done.size(), Quests.ALL.size()], 23, "italic", Look.INK_SOFT))
	var list := _scroll(v)
	if all.is_empty():
		_para(list, "Nobody has asked for anything%s. People have to know you a little first. Say good morning." % (" else" if not done.is_empty() else ""), 27, "hand")
	for id: String in all:
		var q: Dictionary = Quests.ALL[id]
		var s := Quests.next(id)
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", Look.flat(Look.PAPER_DARK, 18, 12))
		list.add_child(p)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		p.add_child(row)
		var path := "res://assets/icons/people/%s.png" % q.who
		row.add_child(Look.picture(load(path) if ResourceLoader.exists(path) else null, 96))
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(c)
		c.add_child(Look.words("%s  (%s)" % [q.title, People.called(q.who)], 27, "bold"))
		_para(c, Quests.goal(id), 25, "hand")
		var needs := Quests.needs(s)
		if not needs.is_empty():
			c.add_child(_needs(needs))
		var b := Button.new()
		var led: bool = str(Game.flags.get("led_by", "")) == id
		b.text = "Lighting the way" if led else "Show me the way"
		b.disabled = led
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.pressed.connect(func() -> void:
			Game.set_flag("led_by", id)
			world.story.look_again()
			songbook("quests"))
		row.add_child(b)
	if not done.is_empty():
		_para(list, "Done: " + ", ".join(done.map(func(id: String) -> String: return Quests.ALL[id].title)), 22, "italic", Look.INK_SOFT)


func _page_people(v: VBoxContainer) -> void:
	var list := _scroll(v)
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 16)
	g.add_theme_constant_override("v_separation", 14)
	list.add_child(g)
	for id: String in People.EVERYBODY:
		var met: bool = Game.talked.has(id) or id in ["father", "maya"]
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", Look.flat(Look.PAPER_DARK, 18, 12))
		p.custom_minimum_size = Vector2(530, 150)
		g.add_child(p)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		p.add_child(row)
		var path := "res://assets/icons/people/%s.png" % id
		var pic := Look.picture(load(path) if ResourceLoader.exists(path) else null, 120)
		pic.modulate = Color.WHITE if met else Color(0.25, 0.15, 0.22, 0.85)
		row.add_child(pic)
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 0)
		row.add_child(c)
		var who: Dictionary = People.ALL[id]
		c.add_child(Look.words("%s, %s" % [who.name, (who.role as String).to_lower()] if met else "Somebody you know", 26, "bold"))
		var hs := HBoxContainer.new()
		hs.add_theme_constant_override("separation", 2)
		for i in People.MOST_HEARTS:
			hs.add_child(Look.picture(load("res://assets/icons/ui/heart%s.png" % ("" if i < Game.heart_level(id) else "_empty")), 26))
		c.add_child(hs)
		_para(c, who.about if met else "(You have not said good morning yet.%s)" % ("" if id in People.VILLAGERS else " " + Folk.WHERE.get(who.home, "")), 20, "italic", Look.INK_SOFT)
		var known := []
		for it: String in Items.ALL:
			if Game.flag("taste_%s_%s" % [id, it]):
				known.append(Items.called(it).to_lower())
		if not known.is_empty():
			_para(c, "Likes: " + ", ".join(known), 20, "bold", Look.TEAL)


func _page_wild(v: VBoxContainer) -> void:
	v.add_child(Look.words("The valley is %s.  Make a place, put it where it belongs, and see who turns up in the morning." % Neighbours.life_word(Game.life()).to_lower(), 23, "italic", Look.INK_SOFT))
	var list := _scroll(v)
	for id: String in Neighbours.ALL:
		var n: Dictionary = Neighbours.ALL[id]
		var here: bool = Game.friends.has(id)
		var close: bool = Game.life() >= n.life
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", Look.flat(Look.PAPER_DARK if here or close else Color(Look.PAPER_DARK, 0.45), 18, 12))
		list.add_child(p)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 16)
		p.add_child(row)
		var path := "res://assets/icons/animals/%s.png" % id
		var pic := Look.picture(load(path) if ResourceLoader.exists(path) else null, 110)
		pic.modulate = Color.WHITE if here else Color(0.25, 0.15, 0.22, 0.8 if close else 0.35)
		row.add_child(pic)
		var c := VBoxContainer.new()
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(c)
		if here:
			var f: Dictionary = Game.friends[id]
			var hs := HBoxContainer.new()
			hs.add_child(Look.words("%s, %s   " % [n.name, n.kind.to_lower()], 27, "bold"))
			for i in 3:
				hs.add_child(Look.picture(load("res://assets/icons/ui/heart%s.png" % ("" if i < f.heart else "_empty")), 26))
			c.add_child(hs)
			_para(c, n.about, 22, "italic", Look.INK_SOFT)
			var k: Dictionary = Neighbours.KNACKS[n.knack]
			_para(c, ("%s: %s" % [k.name, k.text]) if Game.has_knack(n.knack) else "Knows something. A favourite meal might bring it up. (Likes %s.)" % Items.together(n.likes.map(Items.in_general)), 22, "bold", Look.TEAL)
		elif close:
			_para(c, "Somebody who has not decided yet", 27, "bold")
			_para(c, n.hint, 22, "italic", Look.INK_SOFT)
			var parts := []
			for k: String in n.pieces:
				parts.append(Items.some(k, n.pieces[k]))
			_para(c, "Wants %s. %s" % [Items.together(parts), {"woods": "Under trees.", "meadow": "In the open.", "shore": "By the water.", "any": "Anywhere quiet."}[n.where]], 22, "bold", Look.TEAL)
		else:
			_para(c, "Too quiet here for this one, so far.", 24, "italic", Look.INK_SOFT)


func _page_song(v: VBoxContainer) -> void:
	var list := _scroll(v)
	_para(list, "For Somebody on the Other Side of the Light", 34, "title")
	_para(list, "(working title) (all titles are working titles)", 22, "italic", Look.INK_SOFT)
	list.add_child(Look.gap(0, 8))
	for l: Array in Story.SONG:
		if Game.flag(l[0]):
			_para(list, l[1], 32, "hand")
		else:
			_para(list, "~ ~ ~ ~ ~", 28, "hand", Color(Look.INK, 0.28))


func _page_pictures(v: VBoxContainer) -> void:
	var list := _scroll(v)
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 16)
	g.add_theme_constant_override("v_separation", 16)
	list.add_child(g)
	var any := false
	for name_: String in Polaroids.names():
		any = true
		g.add_child(Polaroids.card(name_, 340))
	if not any:
		_para(list, "Nothing yet. (You keep forgetting to stop and look.)", 27, "italic", Look.INK_SOFT)
	else:
		_para(list, "%s takes a picture any time." % Keys.label("snap"), 21, "italic", Look.INK_SOFT)


func polaroid(name_: String) -> void:
	world.box.aside()
	world.box.hide_light()
	world.hud.shown(false)
	world.box.without_bars(true)
	var img := Polaroids.early(name_)
	if img == null and DisplayServer.get_name() == "headless":        # without a screen nothing is ever drawn
		img = Image.create_empty(64, 36, false, Image.FORMAT_RGB8)
	elif img == null:
		await RenderingServer.frame_post_draw
		img = get_viewport().get_texture().get_image()
	world.box.without_bars(false)
	Polaroids.keep(name_, img)
	Sound.play("shutter", -4.0)
	var holder := Control.new()
	holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.theme = Look.theme()
	add_child(holder)
	var c := Polaroids.card(name_, 420)
	holder.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	c.grow_horizontal = Control.GROW_DIRECTION_BOTH
	c.grow_vertical = Control.GROW_DIRECTION_BOTH
	c.pivot_offset = Vector2(230, 190)
	c.rotation = -0.05
	c.scale = Vector2.ONE * 1.25
	c.modulate.a = 0.0
	var t := c.create_tween()
	t.tween_property(c, "modulate:a", 1.0, 0.12)
	t.parallel().tween_property(c, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_interval(1.7)
	t.tween_property(c, "modulate:a", 0.0, 0.4)
	t.tween_callback(holder.queue_free)
	world.hud.shown(true)
	await get_tree().create_timer(1.4).timeout


# --- menu ----------------------------------------------------------------------------------------

func menu() -> void:
	var v := sheet("A moment", Vector2(560, 480), "The valley waits. It is good at that.")
	for b: Array in [["Go on", shut], ["Settings", settings], ["Keys", keys], ["Save and leave", _leave]]:
		var k := Button.new()
		k.text = b[0]
		k.add_theme_font_size_override("font_size", 28)
		k.pressed.connect(b[1])
		v.add_child(k)
	(v.get_child(1) as Button).grab_focus()


func _leave() -> void:
	shut()
	Game.save_game()
	get_tree().reload_current_scene()


func settings() -> void:
	var room := get_viewport().get_visible_rect().size
	SettingsPage.open(sheet("Settings", Vector2(minf(1120, room.x - 30), minf(740, room.y - 24))), world)


func keys() -> void:
	var v := sheet("Keys", Vector2(900, 660))
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 60)
	g.add_theme_constant_override("v_separation", 8)
	v.add_child(g)
	for k: Array in [["interact", "Talk, pick up, open"], ["use", "Use what is in your hand, give it, eat it"], ["sprint", "Run"], ["jump", "Hop"], ["satchel", "Satchel"], ["songbook", "Songbook"],
			["knack", "Use a knack"], ["knack_next", "Another knack"], ["turn_piece", "Turn a piece before putting it down"], ["snap", "Take a picture"], ["menu", "This page"]]:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 12)
		var cap := PanelContainer.new()
		cap.add_theme_stylebox_override("panel", Look.paper(9, 3, 4))
		cap.custom_minimum_size.x = 84
		var l := Look.words(Keys.label(k[0]), 22, "bold")
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cap.add_child(l)
		h.add_child(cap)
		h.add_child(Look.words(k[1], 24))
		g.add_child(h)
	_para(v, "Walk with %s %s %s %s or the left stick, look around with the mouse or the right stick. The numbers and the wheel choose what is in your hand. Ctrl and the wheel move the camera closer. You can change the keys in the settings." % ["up", "left", "down", "right"].map(func(a: String) -> String: return Keys.name_of(a, false)), 22, "italic", Look.INK_SOFT)
