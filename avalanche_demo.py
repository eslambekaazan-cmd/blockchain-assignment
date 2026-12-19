from my_sha256 import sha256, count_different_bits

pairs = [("hello world", "hello worle"),
         ("Alice -> Bob: 30", "Alice -> Bob: 31"),
         ("abc", "abd")]

for a, b in pairs:
    ha, hb = sha256(a), sha256(b)
    diff = count_different_bits(ha, hb)
    print("Input 1: %r -> %s" % (a, ha))
    print("Input 2: %r -> %s" % (b, hb))
    print("Different bits: %d of 256 (%.1f%%)" % (diff, diff / 256 * 100))
    print()