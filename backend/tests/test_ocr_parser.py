from app.services.ocr import parse_back_text, build_extraction


def test_parse_back_extracts_number_and_serial():
    text = """TOPPS CHROME
    © 2025 Topps
    #150  Paul Skenes
    25/50
    """
    p = parse_back_text(text)
    assert p.card_number == "150"
    assert p.serial_number == "25/50"
    assert p.copyright_year == 2025
    assert p.set_name and "Topps" in p.set_name


def test_build_extraction_handles_missing_text():
    e = build_extraction("", "")
    assert e.card_number is None
    assert e.raw_text_back is None
