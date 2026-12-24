// java-kind: library

package com.example;

public record CompactConstructorNotJudged(boolean compact) {
    public CompactConstructorNotJudged {
        if (compact) {
            step();
        }
    }

    static void step() {
    }
}
