# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Mr Miro
"""The film's own sets (Short 07), wrapped for sets.load with marked spots, 3 tested cameras and the time switch.
Their modules (liquor_day, liquor_interior, beach_gym, beach_extra, causeway, motel_night) are NOT edited: this file
only calls their build functions, then applies the library time of day (tod.apply) on top.

    info = sets.load("liquor_interior", time="night")
"""
import geo
import tod

SUN = {"day": (-0.55, -0.7, 0.5), "golden": (-0.8, -0.45, 0.18)}


def _liquor_day(sc):
    import liquor_day
    liquor_day.build(sc, with_cast=False)


def _liquor_interior(sc):
    import liquor_interior
    liquor_interior.build(sc)


def _beach_gym(sc):
    import beach_gym
    beach_gym.build(sc)


def _beach_extra(sc):
    import beach_extra
    import beach_gym
    C0 = beach_gym.build(sc, with_extras=False)
    beach_extra.beach_bar(C0, 40.0)
    beach_extra.retreat(C0, -40.0)


def _causeway(sc):
    import causeway
    causeway.build(sc)


def _motel_night(sc):
    import motel_night
    motel_night.build(sc)


D = 6.0 + 0.02            # the causeway deck height (causeway.DECK)

SETS = {
    "liquor_interior": dict(
        build=_liquor_interior, main="counter_customer",
        spots={"counter_customer": dict(loc=(-2.85, 2.7, 0.0), yaw=-0.95, kind="stand"),
               "counter_date": dict(loc=(-2.5, 2.3, 0.0), yaw=-0.75, kind="stand"),
               "clerk": dict(loc=(-4.95, 3.15, 0.0), yaw=1.0, kind="stand"),
               "counter_side": dict(loc=(-2.85, 3.35, 0.0), yaw=-1.75, kind="stand")},
        cams={"wide": ((-5.2, 0.6, 2.95), (-3.7, 2.95, 0.9), 22),
              "medium": ((-4.75, 3.1, 1.3), (-2.85, 2.7, 0.92), 32),
              "close": ((-3.95, 2.95, 1.08), (-2.85, 2.7, 1.0), 40)}),
    "liquor_day": dict(
        build=_liquor_day, main="sidewalk_main",
        spots={"sidewalk_main": dict(loc=(0.4, -1.2, 0.15), yaw=0.0, kind="stand"),
               "sidewalk_left": dict(loc=(-2.2, -2.2, 0.15), yaw=0.3, kind="stand"),
               "sidewalk_right": dict(loc=(2.6, -1.4, 0.15), yaw=-0.3, kind="stand"),
               "walk_in": dict(loc=(-4.6, -2.3, 0.15), yaw=-1.57, kind="walk_in", to=(0.4, -1.2, 0.15))},
        cams={"wide": ((0.6, -7.8, 1.9), (0.4, 1.0, 1.6), 20),
              "medium": ((0.6, -3.3, 1.25), (0.4, -1.2, 1.07), 32),
              "close": ((0.5, -2.35, 1.15), (0.4, -1.2, 1.15), 40)}),
    "beach_gym": dict(
        build=_beach_gym, main="gym_floor",
        spots={"gym_floor": dict(loc=(-0.6, -0.9, 0.04), yaw=0.45, kind="stand"),
               "gym_partner": dict(loc=(0.45, -0.45, 0.04), yaw=-0.55, kind="stand"),
               "walk_in": dict(loc=(-3.0, -1.0, 0.04), yaw=-1.57, kind="walk_in", to=(-0.6, -0.9, 0.04))},
        cams={"wide": ((-0.3, -5.2, 2.1), (-0.1, 0.6, 1.2), 20),
              "medium": ((-0.4, -3.0, 1.2), (-0.6, -0.9, 0.96), 32),
              "close": ((-0.45, -2.05, 1.08), (-0.6, -0.9, 1.02), 40)}),
    "beach_extra": dict(                       # the beach bar (x 40) and the meditation retreat (x -40)
        build=_beach_extra, main="bar_front",
        spots={"bar_front": dict(loc=(40.0, -0.6, 0.0), yaw=0.0, kind="stand"),
               "bar_stool_left": dict(loc=(39.45, 0.25, 0.0), yaw=1.02, kind="sit", sit=0.8, feet_z=0.32),
               "bar_stool_right": dict(loc=(40.55, 0.25, 0.0), yaw=-1.02, kind="sit", sit=0.8, feet_z=0.32),
               "bartender": dict(loc=(40.42, 1.25, 0.34), yaw=-0.15, kind="stand"),
               "retreat_mat": dict(loc=(-40.0, 1.6, 0.25), yaw=0.0, kind="sit", sit=0.16, legs="cross"),
               "retreat_front": dict(loc=(-40.0, 0.4, 0.0), yaw=0.0, kind="stand")},
        cams={"wide": ((40.3, -5.0, 1.8), (40.0, 0.8, 1.4), 22),
              "medium": ((40.2, -2.7, 1.2), (40.0, -0.6, 0.96), 32),
              "close": ((40.1, -1.75, 1.08), (40.0, -0.6, 1.02), 40)}),
    "causeway": dict(
        build=_causeway, main="shoulder",
        spots={"shoulder": dict(loc=(0.0, -3.6, D), yaw=0.0, kind="stand"),
               "car_driver": dict(loc=(-0.25, -1.48, D), yaw=1.57, kind="sit", sit=1.1, feet_z=0.98)},
        cams={"wide": ((-1.5, -10.0, D + 2.2), (0.0, 0.0, D + 1.3), 20),
              "medium": ((0.2, -5.7, D + 1.2), (0.0, -3.6, D + 0.96), 32),
              "close": ((0.15, -4.75, D + 1.08), (0.0, -3.6, D + 1.02), 40)}),
    "motel_night": dict(
        build=_motel_night, main="pool_deck",
        spots={"pool_deck": dict(loc=(1.8, -3.9, 0.0), yaw=0.0, kind="stand"),
               "lounger": dict(loc=(1.8, -3.35, 0.0), yaw=0.0, kind="sit", sit=0.42, legs="lounge"),
               "balcony": dict(loc=(2.0, 6.15, 3.3), yaw=0.2, kind="stand")},
        cams={"wide": ((1.6, -10.0, 2.3), (1.8, -1.5, 1.6), 20),
              "medium": ((1.7, -6.0, 1.2), (1.8, -3.9, 0.96), 32),
              "close": ((1.75, -5.05, 1.08), (1.8, -3.9, 1.02), 40)}),
}


def load(set_id, time, sc):
    s = SETS[set_id]
    geo.collection("Set")
    s["build"](sc)
    tod.apply(sc, time, sun=SUN)
    return dict(id=set_id, time=time, spots=s["spots"], cams=s["cams"], main=s["main"])


# set_check reads MAIN/SPOTS/CAMS from the module for library sets; for these it uses the info returned by load()
