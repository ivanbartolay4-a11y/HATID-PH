# -*- coding: utf-8 -*-
"""Rebuild the Jollibee menu in index.html to the full PH menu (real item names & realistic prices)."""
import re, sys

HTML = "/home/user/index.html"

# (name, description, price, emoji, category, photo key)
MENU = [
 # ---------------- CHICKENJOY ----------------
 ("1-pc Chickenjoy Solo","Crispylicious, juicylicious na Chickenjoy na may kanin at gravy. Walang kasamang inumin.",98,"🍗","Chickenjoy","chicken_solo_piece"),
 ("1-pc Chickenjoy w/ Rice","Isang piraso, kanin at gravy",99,"🍗","Chickenjoy","chicken_rice"),
 ("1-pc Chickenjoy w/ Drink","Solo + regular drink",111,"🥤","Chickenjoy","combo_chicken_fries_coke"),
 ("2-pc Chickenjoy Solo","Dalawang piraso, walang kanin",169,"🍗","Chickenjoy","fried_chicken"),
 ("2-pc Chickenjoy w/ Rice","Two pieces, rice and gravy",169,"🍗","Chickenjoy","chicken_rice"),
 ("2-pc Chickenjoy w/ Drink","Two pieces + regular drink",185,"🥤","Chickenjoy","combo_chicken_fries_coke"),
 ("1-pc Chickenjoy w/ Jolly Spaghetti","Chicken + sweet-style spaghetti",135,"🍝","Chickenjoy","combo_chicken_spaghetti_coke"),
 ("1-pc Chickenjoy w/ Burger Steak","Chicken + burger steak with gravy",135,"🍛","Chickenjoy","combo_burger_meal"),
 ("1-pc Chickenjoy w/ Palabok","Chicken + Palabok Fiesta",169,"🍜","Chickenjoy","combo_chicken_noodles"),
 ("1-pc Chickenjoy w/ Fries (Solo)","Chicken + regular Jolly Crispy Fries",138,"🍟","Chickenjoy","combo_chicken_fries_coke"),
 ("1-pc Chickenjoy w/ Fries & Drink","Chicken, fries, gravy + drink",165,"🍟","Chickenjoy","combo_chicken_fries_coke"),
 ("6-pc Chickenjoy Bucket","Good for 3, with gravy",467,"🪣","Chickenjoy","chicken_bucket"),
 ("8-pc Chickenjoy Bucket","Good for the whole barkada",573,"🪣","Chickenjoy","chicken_bucket"),
 # ---------------- JOLLY SPAGHETTI & PALABOK ----------------
 ("Jolly Spaghetti Solo","Sweet-style spaghetti, ham at cheese",69,"🍝","Jolly Spaghetti & Palabok","spaghetti"),
 ("Jolly Spaghetti w/ Drink","Spaghetti + regular drink",82,"🥤","Jolly Spaghetti & Palabok","combo_spaghetti_coke"),
 ("Jolly Spaghetti w/ Yumburger","Spaghetti + Yumburger",127,"🍔","Jolly Spaghetti & Palabok","combo_burger_fries_coke"),
 ("Jolly Spaghetti w/ Burger Steak","Spaghetti + burger steak",119,"🍛","Jolly Spaghetti & Palabok","combo_burger_meal"),
 ("Jolly Spaghetti w/ Fries & Drink","Spaghetti, fries + drink",133,"🍟","Jolly Spaghetti & Palabok","combo_spaghetti_coke"),
 ("Jolly Spaghetti Family Pan","Good for 5 people",260,"🍝","Jolly Spaghetti & Palabok","spaghetti"),
 ("Palabok Solo","Bihon, garlic sauce, chicharon, itlog",99,"🍜","Jolly Spaghetti & Palabok","noodles"),
 ("Palabok w/ Drink","Palabok + regular drink",112,"🥤","Jolly Spaghetti & Palabok","combo_chicken_noodles"),
 ("1-pc Chickenjoy w/ Palabok & Drink","Chicken, palabok + drink",196,"🍜","Jolly Spaghetti & Palabok","combo_chicken_noodles"),
 ("Palabok Family Pan","Good for 5 people",530,"🍜","Jolly Spaghetti & Palabok","combo_chicken_noodles"),
 # ---------------- BURGER STEAK ----------------
 ("1-pc Burger Steak Solo","With mushroom gravy",69,"🍛","Burger Steak","combo_burger_meal"),
 ("1-pc Burger Steak w/ Drink","Burger steak + regular drink",82,"🥤","Burger Steak","combo_burger_meal"),
 ("2-pc Burger Steak Solo","Two patties, extra gravy",122,"🍛","Burger Steak","combo_burger_meal"),
 ("2-pc Burger Steak w/ Drink","Two patties + regular drink",139,"🥤","Burger Steak","combo_burger_meal"),
 ("1-pc Burger Steak w/ Fries & Drink","Patty, fries + drink",133,"🍟","Burger Steak","combo_burger_fries_coke"),
 ("Ultimate Burger Steak w/ Rice","Tatlong patty, gravy overload",180,"🍛","Burger Steak","combo_burger_meal"),
 ("1-pc Burger Steak w/ Shanghai","With lumpiang shanghai",128,"🌯","Burger Steak","nuggets"),
 ("6-pc Burger Steak Family Pan","Good for 6 people",355,"🍛","Burger Steak","combo_bucket_family"),
 ("8-pc Burger Steak Family Pan","Good for 8 people",470,"🍛","Burger Steak","combo_bucket_family"),
 # ---------------- YUMBURGER & BURGERS ----------------
 ("Yumburger","The classic langhap-sarap",44,"🍔","Yumburger","burger"),
 ("Cheesy Yumburger","With a slice of cheese",62,"🧀","Yumburger","burger"),
 ("Double Yumburger","Two patties, double sarap",75,"🍔","Yumburger","burger"),
 ("Bacon Cheesy Yumburger","Bacon, cheese, special sauce",85,"🥓","Yumburger","burger"),
 ("Amazing Aloha Yumburger","Pineapple, bacon, cheese",95,"🍍","Yumburger","burger"),
 ("Champ","Their biggest burger",155,"🍔","Yumburger","burger"),
 ("Yumburger Bundle","4 Yumburgers, good for sharing",382,"🍔","Yumburger","combo_burger_fries_coke"),
 # ---------------- CHICKEN SANDWICH & JOLLY HOTDOG ----------------
 ("Crunchy Chicken Sandwich","Crispy chicken fillet, mayo, brioche bun",89,"🥪","Chicken Sandwich & Hotdog","chicken_sandwich"),
 ("Chicken Sandwich Supreme","Thick chicken thigh fillet sandwich",149,"🥪","Chicken Sandwich & Hotdog","chicken_sandwich"),
 ("Chicken Sandwich Supreme w/ Fries & Drink","Sandwich, fries + drink",227,"🍟","Chicken Sandwich & Hotdog","combo_chicken_fries_coke"),
 ("Spicy Chicken Sandwich","Chicken sandwich na may anghang",99,"🌶️","Chicken Sandwich & Hotdog","chicken_sandwich"),
 ("Cheesy Classic Jolly Hotdog","Hotdog, cheese sauce, toasted bun",85,"🌭","Chicken Sandwich & Hotdog","hotdog"),
 ("Cheesy Classic Jolly Hotdog w/ Drink","Hotdog + regular drink",114,"🥤","Chicken Sandwich & Hotdog","hotdog"),
 ("Cheesy Classic Jolly Hotdog w/ Fries & Drink","Hotdog, fries + drink",154,"🍟","Chicken Sandwich & Hotdog","combo_chicken_fries_coke"),
 ("Ultimate Jolly Hotdog w/ Fries & Drink","Loaded hotdog, fries + drink",160,"🌭","Chicken Sandwich & Hotdog","hotdog"),
 # ---------------- CHICKEN NUGGETS ----------------
 ("4-pc Chicken Nuggets Solo","Bite-size, with dipping sauce",65,"🍗","Chicken Nuggets","nuggets"),
 ("6-pc Chicken Nuggets Solo","Anim na piraso + dip",105,"🍗","Chicken Nuggets","nuggets"),
 ("6-pc Chicken Nuggets w/ Fries & Drink","Nuggets, fries + drink",169,"🍟","Chicken Nuggets","combo_chicken_fries_coke"),
 ("10-pc Chicken Nuggets","Good for sharing",186,"🍗","Chicken Nuggets","nuggets"),
 ("4-pc Chicken Nuggets Kids Meal","Nuggets, rice, juice + toy",120,"🧸","Chicken Nuggets","nuggets"),
 # ---------------- SUPER MEALS ----------------
 ("1-pc Chickenjoy w/ Regular Fries & Half Jolly Spaghetti Super Meal","Chicken, fries, half spaghetti + drink",191,"🍗","Super Meals","combo_chicken_spaghetti_coke"),
 ("1-pc Chickenjoy w/ Burger Steak & Half Spaghetti Super Meal","Chicken, burger steak, half spaghetti + drink",212,"🍛","Super Meals","combo_burger_meal"),
 ("Yumburger w/ Half Spaghetti & Fries Super Meal","Yumburger, half spaghetti, fries + drink",137,"🍔","Super Meals","combo_burger_fries_coke"),
 ("Burger Steak w/ Half Spaghetti Super Meal","Burger steak, half spaghetti + drink",180,"🍝","Super Meals","combo_burger_meal"),
 # ---------------- BREAKFAST JOYS ----------------
 ("Pancake w/ Butter & Syrup","Fluffy pancakes, 2-pc",75,"🥞","Breakfast Joys","coffee_pastry"),
 ("Longganisa w/ Rice & Egg","Garlic rice, itlog, sweet longganisa",125,"🌭","Breakfast Joys","rice_bowl"),
 ("Corned Beef w/ Rice & Egg","Cornsilog — all day breakfast",135,"🍳","Breakfast Joys","rice_bowl"),
 ("Beef Tapa w/ Rice & Egg","Tapsilog, classic",145,"🥩","Breakfast Joys","rice_bowl"),
 ("Bangus w/ Rice & Egg","Bangsilog, boneless bangus",155,"🐟","Breakfast Joys","rice_bowl"),
 ("Breakfast w/ Coffee","Silog meal + brewed coffee",149,"☕","Breakfast Joys","combo_pie_coffee"),
 # ---------------- SIDES & DESSERTS ----------------
 ("Jolly Crispy Fries (Regular)","Golden, hot, salted",49,"🍟","Sides & Desserts","fries"),
 ("Jolly Crispy Fries (Large)","Bigger serving",69,"🍟","Sides & Desserts","fries"),
 ("Jolly Crispy Fries (Jumbo)","For sharing",89,"🍟","Sides & Desserts","fries"),
 ("Peach Mango Pie","Warm, flaky, sweet",45,"🥧","Sides & Desserts","pie"),
 ("Choco Mallow Pie","Chocolate & marshmallow filling",45,"🍫","Sides & Desserts","pie_choco"),
 ("Tuna Pie Solo","Creamy tuna sa flaky crust",53,"🥧","Sides & Desserts","pie"),
 ("Tuna Pie Trio","Tatlong tuna pie, tipid",156,"🥧","Sides & Desserts","pie"),
 ("Ube Cheese Pie","Ube at cheese sa crispy crust",50,"🍠","Sides & Desserts","pie"),
 ("Vanilla Sundae","Creamy soft-serve",39,"🍨","Sides & Desserts","sundae_vanilla2"),
 ("Choco Sundae","With chocolate syrup",49,"🍫","Sides & Desserts","sundae_choco2"),
 ("Cookies & Cream Sundae","Crushed cookie topping",59,"🍪","Sides & Desserts","sundae_choco2"),
 ("Buko Pandan Sundae","Buko pandan sa soft-serve",63,"🥥","Sides & Desserts","sundae_vanilla2"),
 ("Coke Float","Vanilla soft-serve on Coke",65,"🥤","Sides & Desserts","coke_float"),
 ("Extra Rice","Isang buong cup ng kanin",27,"🍚","Sides & Desserts","rice_dome"),
 ("Gravy Cup","Extra Chickenjoy gravy",15,"🥣","Sides & Desserts","gravy"),
 # ---------------- FAMILY MEALS ----------------
 ("Family Super Meal A (6-pc)","6-pc Chickenjoy, 3 rice, 3 sides, 3 pies, 3 drinks",915,"🍗","Family Meals","combo_bucket_family"),
 ("Family Super Meal A (8-pc)","8-pc Chickenjoy, 4 rice, 4 sides, 4 pies, 4 drinks",1145,"🍗","Family Meals","combo_bucket_family"),
 ("Family Super Meal B (6-pc)","6-pc Chickenjoy, 3 rice, 3 spaghetti, 3 drinks",825,"🍝","Family Meals","combo_bucket_family"),
 ("Family Super Meal B (8-pc)","8-pc Chickenjoy, 4 rice, 4 spaghetti, 4 drinks",1100,"🍝","Family Meals","combo_bucket_family"),
 ("Chickenjoy Bucket Family Meal","6-pc bucket, rice, gravy, drinks",758,"🪣","Family Meals","combo_bucket_coke"),
 ("4-pc Chickenjoy Family Box","4 pieces, gravy — good for 2",326,"🍗","Family Meals","chicken_bucket"),
 ("6-pc Chickenjoy w/ Jolly Spaghetti Family Pan","Bucket + spaghetti family pan",679,"🪣","Family Meals","combo_bucket_coke"),
 ("8-pc Chickenjoy w/ Jolly Spaghetti Family Pan","Bigger bucket + spaghetti pan",774,"🪣","Family Meals","combo_bucket_coke"),
 ("6-pc Chickenjoy w/ Palabok Family Pan","Bucket + palabok family pan",894,"🍜","Family Meals","combo_chicken_noodles"),
 ("8-pc Chickenjoy w/ Palabok Family Pan","Bigger bucket + palabok pan",1054,"🍜","Family Meals","combo_chicken_noodles"),
 # ---------------- KIDS MEAL ----------------
 ("1-pc Chickenjoy Kids Meal","Chickenjoy, rice, juice + toy",149,"🧸","Kids Meal","combo_chicken_fries_coke"),
 ("Jolly Spaghetti Kids Meal","Spaghetti, juice + toy",128,"🧸","Kids Meal","combo_spaghetti_coke"),
 ("Burger Steak Kids Meal","Burger steak, rice, juice + toy",125,"🧸","Kids Meal","combo_burger_meal"),
 ("Yumburger Kids Meal","Yumburger, fries, juice + toy",135,"🧸","Kids Meal","combo_burger_fries_coke"),
 # ---------------- DRINKS ----------------
 ("Coke (Regular)","Chilled, with ice",55,"🥤","Drinks","coke_cup"),
 ("Coke Zero (Regular)","No sugar cola",55,"🥤","Drinks","coke_cup"),
 ("Royal (Regular)","Orange soda",55,"🥤","Drinks","soda"),
 ("Sprite (Regular)","Lemon-lime",55,"🥤","Drinks","soda"),
 ("Pineapple Juice","Sweet at malamig",65,"🧃","Drinks","soda"),
 ("Iced Tea (Regular)","House-brewed",55,"🧊","Drinks","soda"),
 ("Coke 1.5L","Good for sharing",99,"🥤","Drinks","coke_cup"),
 ("Brewed Coffee","Hot, fresh",49,"☕","Drinks","coffee"),
]

CAT_ORDER = ["Chickenjoy","Jolly Spaghetti & Palabok","Burger Steak","Yumburger",
             "Chicken Sandwich & Hotdog","Chicken Nuggets","Super Meals","Breakfast Joys",
             "Sides & Desserts","Family Meals","Kids Meal","Drinks"]

def line(n,d,p,e,c,img):
    def esc(s): return s.replace('\\','\\\\').replace('"','\\"')
    return '      { n: "%s", d: "%s", p: %d, e: "%s", c: "%s", img: "%s" },' % (
        esc(n), esc(d), p, e, esc(c), img)

def main():
    rows = [m for m in MENU]
    # order rows by CAT_ORDER then original order inside a category
    rows.sort(key=lambda m: CAT_ORDER.index(m[4]))
    body = "\n".join(line(*r) for r in rows)
    html = open(HTML, encoding="utf-8").read()
    start = html.index('{ id: "jollibee"')
    mstart = html.index("menu: [", start) + len("menu: [")
    mend = html.index("]},", mstart)
    old = html[mstart:mend]
    html = html[:mstart] + "\n" + body + "\n    " + html[mend:]
    open(HTML, "w", encoding="utf-8").write(html)
    from collections import Counter
    cnt = Counter(r[4] for r in rows)
    print("items:", len(rows))
    for c in CAT_ORDER: print("  %-30s %d" % (c, cnt[c]))
    print("old block chars:", len(old), "-> new:", len(body))

if __name__ == "__main__":
    main()
