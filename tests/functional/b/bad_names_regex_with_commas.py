"""Test that bad-names-rgxs works with regular expressions containing commas."""
# pylint: disable=missing-docstring

# Test variables that match (fo){1,3} - meaning "fo" repeated 1 to 3 times
fo = 1  # [disallowed-name]
fofo = 2  # [disallowed-name]
fofofo = 3  # [disallowed-name]

# Test variables that don't match the bad-names-rgxs but violate UPPER_CASE style
fofofofoo = 4  # [invalid-name]
foo = 5  # [invalid-name]

# Test variables that match ba{1,2}r - meaning "b" followed by 1-2 "a"s then "r"
bar = 6  # [disallowed-name]
baar = 7  # [disallowed-name]

# Test variable that doesn't match the bad-names-rgxs but violates UPPER_CASE style
baaar = 8  # [invalid-name]

# This should be fine
GOOD_NAME = 9
