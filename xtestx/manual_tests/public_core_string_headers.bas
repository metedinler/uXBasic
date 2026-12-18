INCLUDE "include/core.uxmh"
INCLUDE "include/core.uxmh"
INCLUDE "include/string.uxmh"
INCLUDE "include/string.uxmh"

PRINT UXB_TRUE
PRINT UXB_FALSE
PRINT LEN("alpha")
PRINT LEFT("alpha", 2)

ASSERT UXB_TRUE = TRUE
ASSERT UXB_FALSE = FALSE
ASSERT LEN("alpha") = 5
ASSERT LEFT("alpha", 2) = "al"
PRINT "PASS_PUBLIC_HEADERS"
