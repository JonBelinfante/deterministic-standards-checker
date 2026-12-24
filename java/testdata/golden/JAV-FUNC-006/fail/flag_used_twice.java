// java-kind: library

package com.example;

public class FlagUsedTwice {
    String render(boolean compact) {
        if (compact) {
            step();
        }
        return compact ? "short" : "long";
    }

    void step() {
    }
}
