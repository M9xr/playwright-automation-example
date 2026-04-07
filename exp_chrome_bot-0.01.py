# Bot do expienia
# By M9xr

from playwright.sync_api import sync_playwright
import time, random, sys, select, math

login = "xyz"   # Put your login here
password = "xyz" # Put your password here
directions = ["ArrowUp", "ArrowRight", "ArrowDown", "ArrowLeft"]


# Returns current hero position
def get_hero_position(page):
    hero = page.locator("#hero")
    hero_style = hero.get_attribute("style")

    left = None
    top = None

    for part in hero_style.split(";"):
        part = part.strip()
        if part.startswith("left"):
            left = float(part.split(":")[1].replace("px","").strip())
        elif part.startswith("top"):
            top = float(part.split(":")[1].replace("px","").strip())

    return left, top


# Return screen position
def get_screen_position(page):
    screen = page.locator("#bground")
    screen_style = screen.get_attribute("style")

    left = None
    top = None

    for part in screen_style.split(";"):
        part = part.strip()
        if part.startswith("left"):
            left = int(part.split(":")[1].replace("px","").strip())
        elif part.startswith("top"):
            top = int(part.split(":")[1].replace("px","").strip())

    x1 = left
    y1 = top
    x2 = left + 512
    y2 = top + 512
    return x1, y1, x2, y2

# Solve captcha
def get_captcha_solved(page):
    time.sleep(random.uniform(1.51, 5.06))
    if not page.locator('span.gfont[name="Potwierdzam"]').is_visible():
        print("Clicking on \"Solve now\"")
        page.locator('span[name="Rozwiąż teraz"]').click()
    
    page.wait_for_selector('#captcha span.gfont', timeout=5000)
    print("Clicking on correct answers...")

    options = page.locator('#captcha span.gfont')
    count = options.count()

    for i in range(count):
        el = options.nth(i)
        name = el.get_attribute("name")
        if name and "*" in name:
            print("CLICKING:", name)
            time.sleep(random.uniform(0.51, 1.06))
            el.locator("xpath=ancestor::div[contains(@class, 'btn')]").click()
    
    print("Confirming captcha...")
    confirm = page.locator('span.gfont[name="Potwierdzam"]')

    if confirm.is_visible():
        confirm.locator("xpath=ancestor::div[contains(@class, 'btn')]").click()
        print("Captcha confirmed")
    else:
        print("Confirm button not found!")
    print("Captcha solved")
    return

def get_hp(page):
    life = page.locator("#life1")
    tip = life.get_attribute("tip")

    # Example:
    # "<B>Punkty życia:</B>2 710 / 2 884"
    if not tip:
        return None, None

    try:
        text = tip.split("</B>")[1]
        current, maxhp = text.split("/")

        current = int(current.replace(" ", "").strip())
        maxhp = int(maxhp.replace(" ", "").strip())

        return current, maxhp
    except:
        return None, None




#TODO: Need to check how many potion left. When run out of a stack and hero is still not healed, then the program will try to use
# stack of potions that no longer exist. 
def try_heal(page):
    import re

    last_hp = None

    while True:
        current_hp, max_hp = get_hp(page)

        if not current_hp or not max_hp:
            print("HP read failed")
            return False

        if current_hp >= max_hp:
            print(f"HP full: {current_hp}/{max_hp}")
            return True

        # safety: stop if HP not changing
        if current_hp == last_hp:
            print("HP not changing → stopping heal (dblclick likely not working)")
            return False

        last_hp = current_hp

        items = page.locator(".item[tip*='Leczy']")
        count = items.count()

        if count == 0:
            print("No healing items left!")
            return False

        item = items.nth(0)

        # --- extract name ---
        tip = item.get_attribute("tip")
        name = "Unknown"

        if tip:
            match = re.search(r'item-name.*?>(.*?)<', tip)
            if match:
                name = match.group(1).strip()

        # --- get image element  ---
        img = item.locator("img")

        print(f"Healing using: {name} (HP: {current_hp}/{max_hp})")

        try:
            # ensure visible + hovered
            img.scroll_into_view_if_needed()
            img.hover()

            time.sleep(random.uniform(0.05, 0.12))

            # REAL double-click event
            # because JS requires double-click event, otherwise you will not heal your hero 
            img.dblclick()

        except Exception as e:
            print("Heal click error:", e)
            return False

        # wait for HP update
        time.sleep(random.uniform(0.5, 0.9))




# Sort all mobs by distance
def get_sorted_mobs_by_distance(page, mob_selector):
    mobs = page.locator(mob_selector)
    count = mobs.count()

    if count == 0:
        return []

    hero_x, hero_y = get_hero_position(page)

    mob_list = []

    for i in range(count):
        el = mobs.nth(i)

        style = el.get_attribute("style")
        if not style:
            continue

        left = None
        top = None

        for part in style.split(";"):
            part = part.strip()
            if part.startswith("left"):
                left = float(part.split(":")[1].replace("px","").strip())
            elif part.startswith("top"):
                top = float(part.split(":")[1].replace("px","").strip())

        if left is None or top is None:
            continue

        dist = math.sqrt((hero_x - left)**2 + (hero_y - top)**2)

        mob_id = el.get_attribute("id")

        mob_list.append((mob_id, dist))

    # sort by distance (closest first)
    mob_list.sort(key=lambda x: x[1])

    return mob_list




playwright = sync_playwright().start()

context = playwright.chromium.launch_persistent_context(
    user_data_dir="./profile8",
    #headless=False,
    channel="chrome",
    args=[
        "--start-maximized",
        "--disable-blink-features=AutomationControlled",
        "--disable-backgrounding-occluded-windows",
        "--disable-renderer-backgrounding",
        "--disable-background-timer-throttling"
    ]
)

page = context.new_page()

print("Initializing setup...")
page.add_init_script("""
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined
});

Object.defineProperty(navigator, 'languages', {
    get: () => ['pl-PL', 'pl']
});

Object.defineProperty(navigator, 'plugins', {
    get: () => [1, 2, 3]
});
""")

page.goto('https://margonem.pl')

if not page.locator('div[class="c-btn enter-game"]').is_visible():
    print("Filling login...\n")
    page.wait_for_selector('#login-input')
    page.locator('#login-input').fill(login)

    time.sleep(random.uniform(0.3, 1.5))
    print("Filling password...\n")
    page.locator('#login-password').fill(password)

    time.sleep(random.uniform(0.1, 0.5))
    print("Logging in...\n")
    page.locator('button[id="js-login-btn"]').click()

page.wait_for_selector('div[class="c-btn enter-game"]')
time.sleep(random.uniform(0.2, 0.8))
print("Entering the game...\n")
page.locator('div[class="c-btn enter-game"]').click()

page.wait_for_load_state("networkidle")
page.wait_for_timeout(2000)

state = "idle"
state_end = time.time() + random.uniform(10, 60)
running = True

npc = page.locator('#npc19091')
auto_btn = page.locator('#autobattleButton')
battle = page.locator('#battle')
new_time = time.time() + random.uniform(60, 175)
mob = ".npc[tip*=' lvl']"
enemy_defeated_by_me = 0  
enemy_defeated_by_others = 0
autobattle = page.locator('div[tip="Szybka walka (skrót - F)"][id="autobattleButton"]')
battle_close = page.locator('#battleclose')
captcha_solve = page.locator('span[name="Rozwiąż teraz"]')
captcha_now = page.locator('span.gfont[name="Potwierdzam"]')




try:
    print("Entering the main logic loop...")
    while True:
        time.sleep(0.2)

        if time.time() > new_time:
            print("Making some movement...")
            for _ in range(3):
                move = random.choice(directions)
                hold_time = random.uniform(0.35, 1.6)
                print(f"Moving {move}...")
                page.keyboard.down(move)
                time.sleep(hold_time)
                page.keyboard.up(move)

            new_time = time.time() + random.uniform(110, 175)

        if captcha_solve.is_visible() or captcha_now.is_visible():
            print("Solving captcha...")
            get_captcha_solved(page)

        current_hp, max_hp = get_hp(page)

        if max_hp:
            hp_percent = current_hp / max_hp

            if hp_percent < 0.9:  #  threshold 
                print(f"Low HP: {current_hp}/{max_hp} → healing...")
                try_heal(page)
                time.sleep(random.uniform(0.3, 0.7))

        mob_list = get_sorted_mobs_by_distance(page, mob)

        if len(mob_list) > 0:
            mob_id = mob_list[0][0]  # closest mob
            print(f"Targeting closest mob ID: {mob_id}")
            time.sleep(random.uniform(0.06, 0.26))
            print("-------------------------------------------------------------------------")
            print("Engaging enemy...")
            try:
                page.locator(f"#{mob_id}").click(force=True)
    
                while True:
                    if not autobattle.is_visible() and page.locator(f"#{mob_id}").is_visible():
                        print("Trying to attack enemy...\n")
                        time.sleep(random.uniform(0.3, 1.1))

                        while not autobattle.is_visible():
                            if not page.locator(f"#{mob_id}").is_visible():
                                enemy_defeated_by_others += 1
                                print("Enemy defeated by others")
                                break

                            print("Attacking enemy...")
                            page.locator(f"#{mob_id}").click(force=True)
                            # Hp should be monitored all the time (asyncio needed!
                            current_hp, max_hp = get_hp(page)
                            if current_hp < max_hp:
                                hp_percent = current_hp / max_hp

                                if hp_percent < 0.9:  # threshold
                                    print(f"Low HP: {current_hp}/{max_hp} → healing...")
                                    try_heal(page)
                                    time.sleep(random.uniform(0.3, 0.7))

                            time.sleep(random.uniform(2.4, 4.7))

                    elif autobattle.is_visible():
                        print("Trying to finish the battle...")
                        page.keyboard.press('f')
                        time.sleep(random.uniform(1.21, 2.36))

                        if battle_close.is_visible():
                            battle_close.click()

                        time.sleep(random.uniform(1.01, 1.86))
                        enemy_defeated_by_me += 1
                        print(f"Enemy killed: {enemy_defeated_by_me}")
                        break

                    elif not page.locator(f"#{mob_id}").is_visible() and not autobattle.is_visible():
                        print("Waiting for spawn...")
                        break

            except Exception as e:
                    print("ERROR:", e)

except Exception as e:
    print("ERROR:", e)

time.sleep(100)
