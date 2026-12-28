// java-kind: library

package com.example;

/** Holder. */
record CompactConstructorNoModifier(int low, int high) {
    /** Checks. */
    @Deprecated CompactConstructorNoModifier {
    }
}
