import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/"src"))
from tagger import classify

def test_known_nonveg():
    r=classify({"dish_name":"Chicken Tikka","description":"Tandoor-grilled chicken pieces."})
    assert r["diet"]=="non-veg" and r["needs_review"]=="no"

def test_ambiguous_routes_to_review():
    r=classify({"dish_name":"Thali of the Day","description":"Changes daily."})
    assert r["needs_review"]=="yes" and r["nuts"]==""

def test_egg_is_separate_from_nonveg():
    r=classify({"dish_name":"Egg Curry","description":"Boiled eggs in onion tomato gravy."})
    assert r["diet"]=="egg"
