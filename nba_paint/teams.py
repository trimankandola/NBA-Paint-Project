"""Team colours. The first two are used for the court and the jersey."""

TEAM_COLOURS = {
    "76ers": ["006BB6", "ED174C", "002B5C"],
    "Bucks": ["00471B", "EEE1C6", "0077C0"],
    "Bulls": ["CE1141", "000000"],
    "Cavaliers": ["860038", "FDBB30", "041E42"],
    "Celtics": ["007A33", "BA9653", "963821"],
    "Clippers": ["C8102E", "1D428A", "BEC0C2"],
    "Grizzlies": ["12173F", "5D76A9", "F5B112"],
    "Hawks": ["E03A3E", "26282A", "C1D32F"],
    "Heat": ["98002E", "F9A01B", "000000"],
    "Hornets": ["1D1160", "00788C", "A1A1A4"],
    "Jazz": ["002B5C", "F9A01B", "00471B"],
    "Kings": ["5A2D81", "63727A", "000000"],
    "Knicks": ["006BB6", "F58426", "BEC0C2"],
    "Lakers": ["552583", "FDB927", "000000"],
    "Magic": ["0077C0", "000000", "C4CED4"],
    "Mavericks": ["00538C", "002B5E", "B8C4CA"],
    "Nets": ["000000", "A1A1A4"],
    "Nuggets": ["0E2240", "FEC524", "8B2131", "1D428A"],
    "Pacers": ["002D62", "FDBB30", "BEC0C2"],
    "Pelicans": ["0C2340", "C8102E", "85714D"],
    "Pistons": ["C8102E", "1D42BA", "BEC0C2"],
    "Raptors": ["CE1141", "000000", "A1A1A4", "B4975A"],
    "Rockets": ["CE1141", "000000", "C4CED4"],
    "Spurs": ["000000", "C4CED4"],
    "Suns": ["1D1160", "E56020", "F9AD1B"],
    "Thunder": ["007AC1", "EF3B24", "002D62", "FDBB30"],
    "Timberwolves": ["0C2340", "236192", "78BE20", "9EA2A2"],
    "Trailblazers": ["E03A3E", "000000"],
    "Warriors": ["1D428A", "FFC72C"],
    "Wizards": ["002B5C", "E31837", "C4CED4"],
}


def colours_of(team):
    return [tuple(bytes.fromhex(code)) for code in TEAM_COLOURS[team]]


def swatches(team):
    """The team's colours, then white and black if it has not got them."""
    colours = colours_of(team)
    return colours + [c for c in ((255, 255, 255), (0, 0, 0)) if c not in colours]
