// java-kind: library

package com.example;

public record CompactConstructorNotJudged(int n) {
    public CompactConstructorNotJudged {
        if (n > 0) {
            if (n > 1) {
                if (n > 2) {
                    if (n > 3) {
                        step();
                    }
                }
            }
        }
    }

    static void step() {
    }
}
