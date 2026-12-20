"""ProofBench v1. Public prompts only. See NOTICE for source adaptations."""

PIN = "3237c1496bb7566637d2bacf51c67d8c984d4e56"
IMPORTS = """from Prim.Native.Nat use min, max, suc, zero, ℕ, ◌+◌, ◌-◌, ◌*◌, ◌<◌, ◌≤◌
from std.Path use ap, refl, sym, ◌∙◌, ◌≡◌
"""
LISTS = """data Seq : Type 0 where
  nil : Seq
  cons : ℕ → Seq → Seq

abbrev len : Seq → ℕ
len nil = zero
len (cons x xs) = suc (len xs)

abbrev join : Seq → Seq → Seq
join nil ys = ys
join (cons x xs) ys = cons x (join xs ys)

abbrev prefix : ℕ → Seq → Seq
prefix zero xs = nil
prefix (suc i) nil = nil
prefix (suc i) (cons x xs) = cons x (prefix i xs)

abbrev skip : ℕ → Seq → Seq
skip zero xs = xs
skip (suc i) nil = nil
skip (suc i) (cons x xs) = skip i xs

abbrev put : Seq → ℕ → ℕ → Seq
put nil i v = nil
put (cons x xs) zero v = cons v xs
put (cons x xs) (suc i) v = cons x (put xs i v)

abbrev fill : ℕ → ℕ → Seq
fill zero v = nil
fill (suc i) v = cons v (fill i v)

abbrev readAt : Seq → ℕ → ℕ → ℕ
readAt nil i d = d
readAt (cons x xs) zero d = x
readAt (cons x xs) (suc i) d = readAt xs i d
"""
TASKS = {}


def register(group, name, source, start, old=None):
    assert name not in TASKS and source.count("HOLE") == 1
    TASKS[name] = {"group": group, "source": source, "starter": start, "previous": old}


def induction(name, theorem):
    register("complete", name, IMPORTS + LISTS + "\n" + theorem + " = HOLE\n", "refl")


induction(
    "put-size",
    """law : (xs : Seq) (i v : ℕ) → len (put xs i v) ≡ len xs
law nil i v = refl
law (cons x xs) zero v = refl
law (cons x xs) (suc i) v""",
)
induction(
    "fill-size",
    """law : (i v : ℕ) → len (fill i v) ≡ i
law zero v = refl
law (suc i) v""",
)
induction(
    "split",
    """law : (i : ℕ) (xs : Seq) → join (prefix i xs) (skip i xs) ≡ xs
law zero xs = refl
law (suc i) nil = refl
law (suc i) (cons x xs)""",
)
induction(
    "prefix-full",
    """law : (xs : Seq) → prefix (len xs) xs ≡ xs
law nil = refl
law (cons x xs)""",
)
induction(
    "skip-full",
    """law : (xs : Seq) → skip (len xs) xs ≡ nil
law nil = refl
law (cons x xs)""",
)
induction(
    "prefix-left",
    """law : (xs ys : Seq) → prefix (len xs) (join xs ys) ≡ xs
law nil ys = refl
law (cons x xs) ys""",
)
induction(
    "skip-left",
    """law : (xs ys : Seq) → skip (len xs) (join xs ys) ≡ ys
law nil ys = refl
law (cons x xs) ys""",
)
induction(
    "append-empty",
    """law : (xs : Seq) → join xs nil ≡ xs
law nil = refl
law (cons x xs)""",
)
induction(
    "append-assoc",
    """law : (xs ys zs : Seq) → join (join xs ys) zs ≡ join xs (join ys zs)
law nil ys zs = refl
law (cons x xs) ys zs""",
)
induction(
    "read-fill",
    """law : (i v : ℕ) → readAt (fill i v) i v ≡ v
law zero v = refl
law (suc i) v""",
)


def repair(name, before, after, contract, args, stale):
    def render(body):
        return (
            IMPORTS
            + "abbrev policy : ℕ → ℕ → ℕ\npolicy x y = "
            + body
            + "\n\nlaw : (x y : ℕ) → "
            + contract
            + "\nlaw "
            + args
            + " = HOLE\n"
        )

    register("repair", name, render(after), stale, render(before))


repair("refund", "x", "x + y - y", "policy x y ≡ x", "x y", "refl")
repair("reserve", "x", "x - y + y", "y ≤ x → policy x y ≡ x", "x y h", "refl")
repair("batch", "x + x + y", "2 * x + y", "policy x y ≡ x + x + y", "x y", "refl")
repair("reverse-cost", "x * y", "y * x", "policy x y ≡ x * y", "x y", "refl")
repair("budget", "x + 2", "x + 1", "x + 2 ≤ y → policy x y ≤ y", "x y h", "h")
repair("quota", "x", "min x y", "x ≤ y → policy x y ≡ x", "x y h", "refl")
repair("floor", "y", "max y x", "x ≤ y → policy x y ≡ y", "x y h", "refl")
repair("padding", "x + y", "y + x", "policy x y ≡ x + y", "x y", "refl")
repair("headroom", "y", "y - x", "y ≤ 40 → policy x y ≤ 40", "x y h", "h")
repair("offset", "x", "x + y - 1", "x ≤ 5 → y ≤ 1 → policy x y ≤ 5", "x y h k", "h")


def witness(name, given, new, old):
    register(
        "witness",
        name,
        IMPORTS
        + f"""
abbrev allowed : ℕ → Type 0
allowed x = {given}
abbrev head : ℕ → ℕ → Type 0
head x r = {new}
abbrev base : ℕ → ℕ → Type 0
base x r = {old}

example : (x : ℕ) × (r : ℕ) × (allowed x) × (head x r) × (base x r → ⊥)
example = HOLE
""",
        "(0, 0, omega, omega, λ h. omega)",
    )


witness("limit", "x ≤ 10", "r ≤ x + 1", "r ≤ x")
witness("strict", "0 < x", "r ≤ x", "r < x")
witness("discount", "10 ≤ x", "x - 5 ≤ r", "x - 3 ≤ r")
witness("chunk", "2 ≤ x", "r ≤ x * 4 + 3", "r ≤ x * 4")
witness("window", "x < 8", "r ≡ x + 2", "r ≤ 8")
witness("rounding", "x ≤ 100", "2 * r ≤ x + 1", "2 * r ≤ x")
witness("retry", "x ≤ 3", "r ≤ 2 * x", "r ≤ x + 2")
witness("capacity", "x ≤ 64", "r ≡ 4 * x", "r < 256")
witness("saturate", "x ≤ 10", "r ≡ x - 3", "r ≡ x - 2")
witness("units", "x ≤ 20", "r ≡ 1000 * x", "r ≡ 1024 * x")

# Copyright 2026 Anthropic PBC. Apache-2.0. Adapted from Halves.antt.
CHUNK = """from Prim.Native.Nat use ℕ, ◌%◌, ◌*◌, ◌+◌, ◌-◌, ◌/◌, ◌<◌, ◌≤◌
from native.List use drop, drop-drop, drop-take, get_or, get_or-drop, get_or-take, length, take, take-take, take_of_length-le
from native.Nat use add-mul, div-add-mod', min-eq_left, mod-lt, mul-le-mul_right, zero-mul
from std.List use List
from std.Path use ap, refl, sym, ◌∙◌, ◌≡◌

abbrev chunk : (size place : ℕ) → List ℕ → List ℕ
chunk size place items = take size (drop (place * size) items)

"""
ROOM = """room : (place half size : ℕ) → place < half → place * size + size ≤ half * size
room place half size below = HOLE
"""


def challenge(name, snippet):
    register("chunks", name, CHUNK + snippet + "\n", "refl")


challenge("room", ROOM)
challenge(
    "front",
    """front : (s h p : ℕ) (xs : List ℕ) → p * s + s ≤ h * s → chunk s p (take (h * s) xs) ≡ chunk s p xs
front s h p xs fits = HOLE""",
)
challenge(
    "rest",
    """rest : (s h p : ℕ) (xs : List ℕ) → chunk s p (drop (h * s) xs) ≡ chunk s (h + p) xs
rest s h p xs = HOLE""",
)
challenge(
    "whole",
    """whole : (s : ℕ) (xs : List ℕ) → length xs ≤ s → chunk s 0 xs ≡ xs
whole s xs short = HOLE""",
)
challenge(
    "lookup",
    """lookup : (s i : ℕ) (xs : List ℕ) (d : ℕ) → 0 < s → get_or xs i d ≡ get_or (chunk s (i / s) xs) (i % s) d
lookup s i xs d pos = HOLE""",
)
