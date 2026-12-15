"""Starter tests for the weather module.

These tests deliberately cover only ordinary examples. They show how pytest works,
but they are not a sufficient test suite for the specification in SPECIFICATION.md.
"""
import pytest

from weather import (
    average_temperature,
    filter_by_temperature,
    hottest_measurement,
    parse_measurement,
    parse_time,
)


@pytest.mark.parametrize("time_text, expected", [
    # Führende Nullen
    ("01:01", 61),
    ("1:01", 61),
    ("01:1", 61),
    ("1:1", 61),
    # Stunde & Minute Grenzwerte (0..23 und 0..59)
    ("0:0", 0),
    ("00:00", 0),
    ("23:00", 1380),
    ("00:59", 59),
    ("23:59", 1439),
])
def test_parse_time_valid(time_text, expected):
    assert parse_time(time_text) == expected


@pytest.mark.parametrize("invalid_time", [
    # Zwei numerische Werte und : als Separator
    "00:00:00",
    "00:",
    "10",
    ":00:",
    ":59",
    "",
    "abcd",
    "ab:cd",
    # Leerzeichen & Vorzeichen (nicht rein numerisch)
    " 12:00",
    "12:00 ",
    "12: 00",
    "+12:00",
    # Stunde außerhalb 0..23
    "-1:00",
    "24:00",
    # Minute außerhalb 0..59
    "0:-1",
    "0:60",
    # Kommawerte und falsche Separatoren
    "1,1:2",
    "1:2.1",
    "1.1:2",
    "12;00",
])
def test_parse_time_invalid(invalid_time):
    with pytest.raises(ValueError):
        parse_time(invalid_time)


@pytest.mark.parametrize("line, expected", [
    # Normalfall
    ("Köln;14:21;21.7", ("Köln", 861, 21.7)),
    (" Köln ; 14:21 ; 21.7 ", ("Köln", 861, 21.7)),
    # Ganzzahl wird zu float umgewandelt, negative Temperatur
    ("Bonn;00:00;-5", ("Bonn", 0, -5.0)),
    ("StationX;12:00;-200.5", ("StationX", 720, -200.5)),
    ("StationY;12:00;999.9", ("StationY", 720, 999.9)),
])
def test_parse_measurement_valid(line, expected):
    assert parse_measurement(line) == expected


@pytest.mark.parametrize("line", [
    None,                    
    123,                     
    True,                    
    "",                      
    "Köln;14:21",            
    "Köln;14:21;21.7;extra", 
    ";14:21;21.7",           
    "   ;14:21;21.7",        
    "Köln;25:00;21.7",       
    "Köln;;21.7",            
    "Köln;14:21;warm",       
    "Köln;14:21;",           
    "Köln;14:21;21,7",       
])
def test_parse_measurement_invalid(line):
    with pytest.raises(ValueError):
        parse_measurement(line)




def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5)
    ]


def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)
