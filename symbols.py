"""Cadmus programming symbols, including the joined equality operators."""
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

from letterforms import box


def ampersand(p, level):
    # The upper counter tapers into the diagonal. Allow more room for the
    # crossing strokes in the heavier weights by widening the two bowls.
    w = level
    left, right = 76 - 4*w, 445 + 4*w
    p.moveTo((251, -4))
    p.qCurveTo((left, -4), (left, 173))
    p.lineTo((left, 209))
    p.qCurveTo((left, 306), (196 - 10*w, 386))
    p.lineTo((164 - 10*w, 429))
    p.qCurveTo((106 - 4*w, 504), (106 - 4*w, 571))
    p.lineTo((106 - 4*w, 590))
    p.qCurveTo((106 - 4*w, 740), (255, 740))
    p.lineTo((298, 740))
    p.qCurveTo((right, 740), (right, 590))
    p.lineTo((right, 569))
    p.qCurveTo((right, 475), (304 + 4*w, 372 + 5*w))
    p.lineTo((429, 205 + 9*w))
    p.lineTo((473 - 7*w, 299 + 5*w))
    p.qCurveTo((480 - 7*w, 314 + 5*w), (496 - 7*w, 314 + 5*w))
    p.lineTo((544 + 3*w, 314 + 5*w))
    p.qCurveTo((563 + 3*w, 314 + 5*w), (553 + 3*w, 294 + 5*w))
    p.lineTo((479 + 4*w, 140))
    p.lineTo((566 + 5*w, 24))
    p.qCurveTo((584 + 5*w, 0), (560 + 5*w, 0))
    p.lineTo((511 - 8*w, 0))
    p.qCurveTo((494 - 8*w, 0), (482 - 8*w, 16))
    p.lineTo((429 - 8*w, 84))
    p.qCurveTo((385 - 6*w, -4), (287, -4))
    p.closePath()

    p.moveTo((257, 432 + 7*w))
    p.qCurveTo((368 - 6*w, 515), (368 - 6*w, 575))
    p.lineTo((368 - 6*w, 590))
    p.qCurveTo((368 - 6*w, 670 - 8*w), (295, 670 - 8*w))
    p.lineTo((255, 670 - 8*w))
    p.qCurveTo((183 + 6*w, 670 - 8*w), (183 + 6*w, 590))
    p.lineTo((183 + 6*w, 576))
    p.qCurveTo((183 + 6*w, 524), (221, 477 + 7*w))
    p.closePath()

    p.moveTo((252, 66 + 8*w))
    p.lineTo((287, 66 + 8*w))
    p.qCurveTo((351 - 6*w, 66 + 8*w), (381 - 7*w, 147))
    p.lineTo((241 - 5*w, 327 - 7*w))
    p.qCurveTo((154 + 6*w, 270), (154 + 6*w, 208))
    p.lineTo((154 + 6*w, 171))
    p.qCurveTo((154 + 6*w, 66 + 8*w), (252, 66 + 8*w))
    p.closePath()


def dollar(p, level):
    """Use short inward stems to distinguish the open dollar from an S."""
    w = level
    half = 37 + 4*w
    left, right = 300 - half, 300 + half
    low, high = 101 + 8*w, 634 - 8*w
    depth = 62 - 5*w

    def inner_stem(y, direction):
        # Both ends project into the bowl, leaving the diagonal unobstructed.
        a = 300 - direction * (half - 4)
        b = 600 - a
        end = y + direction * depth
        r = 13 * direction
        p.lineTo((a, end - r))
        p.qCurveTo((a, end), (a + r, end))
        p.lineTo((b - r, end))
        p.qCurveTo((b, end), (b, end - r))
        p.lineTo((b, y))

    p.moveTo((left, -77))
    p.lineTo((left, 29))
    p.qCurveTo((81 - 4*w, 29), (81 - 4*w, 190))
    p.lineTo((81 - 4*w, 202))
    p.qCurveTo((81 - 4*w, 218), (97 - 4*w, 218))
    p.lineTo((141 + 6*w, 218))
    p.qCurveTo((157 + 6*w, 218), (157 + 6*w, 202))
    p.qCurveTo((157 + 6*w, low), (left + 4, low))
    inner_stem(low, 1)
    p.qCurveTo((444 - 6*w, low), (444 - 6*w, 191))
    p.qCurveTo((444 - 6*w, 257 - 5*w), (354, 295 - 5*w))
    p.lineTo((211, 355 - 5*w))
    p.qCurveTo((85 - 4*w, 408 - 5*w), (85 - 4*w, 545))
    p.qCurveTo((85 - 4*w, 706), (left, 706))
    p.lineTo((left, 812))
    p.qCurveTo((left, 836), (left + 24, 836))
    p.lineTo((right - 24, 836))
    p.qCurveTo((right, 836), (right, 812))
    p.lineTo((right, 706))
    p.qCurveTo((516 + 4*w, 706), (516 + 4*w, 548))
    p.lineTo((516 + 4*w, 536))
    p.qCurveTo((516 + 4*w, 520), (500 + 4*w, 520))
    p.lineTo((456 - 6*w, 520))
    p.qCurveTo((440 - 6*w, 520), (440 - 6*w, 536))
    p.qCurveTo((440 - 6*w, high), (right - 4, high))
    inner_stem(high, -1)
    p.qCurveTo((161 + 6*w, high), (161 + 6*w, 545))
    p.qCurveTo((161 + 6*w, 454 + 5*w), (250, 418 + 5*w))
    p.lineTo((393, 358 + 5*w))
    p.qCurveTo((520 + 4*w, 305 + 5*w), (520 + 4*w, 191))
    p.qCurveTo((520 + 4*w, 29), (right, 29))
    p.lineTo((right, -77))
    p.qCurveTo((right, -101), (right - 24, -101))
    p.lineTo((left + 24, -101))
    p.qCurveTo((left, -101), (left, -77))
    p.closePath()


def tilde(p, level):
    # Half a wave and its 180-degree rotation about the math axis.
    w = level
    p.moveTo((66 - 4*w, 317 + 2*w))
    for sign in (1, -1):
        def xy(x, y):
            return 300 + sign * (x - 300), 340 + sign * (y - 340)

        p.qCurveTo(xy(118 - 4*w, 440 + 5*w), xy(205, 440 + 5*w))
        p.qCurveTo(xy(260, 440 + 5*w), xy(327 + 3*w, 369 + 3*w))
        p.qCurveTo(xy(377, 316 + 5*w), xy(399, 316 + 5*w))
        p.qCurveTo(xy(439, 316 + 5*w), xy(471 - 5*w, 393 + 5*w))
        p.qCurveTo(xy(476 - 5*w, 405 + 5*w), xy(489 - 5*w, 400 + 5*w))
        p.lineTo(xy(531 + 4*w, 381 - 2*w))
        p.qCurveTo(xy(541 + 4*w, 376 - 2*w), xy(534 + 4*w, 363 - 2*w))
    p.closePath()


def percent(p, level, italic):
    weight = level / 3
    x = 46 - 5 * weight
    z = x + 232 + 8 * weight
    y = 740 - (289 + 6 * weight)
    stem, bar = 60 + 17 * weight, 57 + 16 * weight
    # Rotate the upper loop around the figure center to draw its counterpart.
    for loop in (p, TransformPen(p, (-1, 0, 0, -1, 600, 736))):
        box(loop, x, y, z, 740, 101)
        box(loop, x + stem, y + bar, z - stem, 740 - bar, 106 - stem, True)

    slope = .455 if italic else .51
    slash = TransformPen(p, (1, 0, slope, 1, 300, 368))
    half = 36 + 10 * weight
    box(slash, -half, -368, half, 368, 23 + 5 * weight)


def symbols(font, weight, italic, slant):
    level = (weight - 400) // 100
    forms = {}
    for name, draw in [('ampersand', ampersand), ('dollar', dollar), ('asciitilde', tilde)]:
        path = TTGlyphPen(None)
        draw(slant(path, italic), level)
        forms[name] = path.glyph()

    path = TTGlyphPen(None)
    percent(slant(path, italic), level, italic)
    forms['percent'] = path.glyph()

    # Retain Iosevka's dot placement and the offsets of the i/j composites.
    dot = font['glyf']['dotaccent']
    path = TTGlyphPen(None)
    size = dot.yMax - dot.yMin
    x = (600 - size) / 2
    box(slant(path, italic), x, dot.yMin, x + size, dot.yMax, size/4)
    forms['dotaccent'] = path.glyph()
    return forms


def equalities(font, weight, italic, slant):
    """Continuous bars for ==, ===, != and !== in Iosevka 33.3.1."""
    level = (weight - 400) // 100
    inset = (88, 85, 83, 81)[level]
    radius = 26 + 3 * level
    # Match the weight and vertical spacing of the standalone equal sign.
    coords = font['glyf']['equal'].coordinates
    bottom, top = min(y for _, y in coords), max(y for _, y in coords)
    inner = min(y for _, y in coords if y > 340)
    forms = {}
    # Extend the hidden rounded ends into the neighboring segment.
    for number, join, x, z in (
        (25982, 'r', inset, 600 + radius),
        (26278, 'l', -radius, 600 - inset),
        (26306, 'm', -radius, 600 + radius),
        (25990, 'l', inset - 600, 600 - inset),
        (26018, 'm', inset - 600, 600 + radius),
    ):
        name = f'.g{number + (26 if italic else 0)}.join-{join}'
        assert font['glyf'][name].numberOfContours == 2
        path = TTGlyphPen(None)
        p = slant(path, italic)
        box(p, x, bottom, z, 680 - inner, radius)
        box(p, x, inner, z, top, radius)
        forms[name] = path.glyph()
    return forms
